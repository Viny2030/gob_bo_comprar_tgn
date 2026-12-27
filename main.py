from fastapi import FastAPI, HTTPException, Request, Depends, Header, Form
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
from pydantic import BaseModel
import asyncio
import os
import re
import json
import logging
import hashlib
import pandas as pd
import httpx
import asyncpg

from extensiones.cobro_tgn import normalizar_df, normalizar_fila
from extensiones import red_rubros
from extensiones.zona_horaria import hoy_ar_str  # el servidor corre en UTC: "hoy" es el de Argentina

# ── PostgreSQL ───────────────────────────────────────────────────────────────
DATABASE_URL = os.getenv("DATABASE_URL", "")
ADMIN_KEY    = os.getenv("ADMIN_KEY", "")

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ── DB pool ──────────────────────────────────────────────────────────────────
db_pool: Optional[asyncpg.Pool] = None

# ── Lifespan — solo PostgreSQL, SIN scraping al arrancar ────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    global db_pool
    if DATABASE_URL:
        try:
            db_pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=5)
            await init_db(db_pool)
            logger.info("✅ PostgreSQL conectado")
        except Exception as e:
            logger.warning(f"⚠️  PostgreSQL no disponible: {e}")
    else:
        logger.warning("⚠️  DATABASE_URL no configurada – estadísticas desactivadas")

    asyncio.create_task(_precalentar_red())  # el primer pedido de /red tardaba ~14 s: se arma al arrancar

    yield

    if db_pool:
        await db_pool.close()

async def _precalentar_red():
    try:
        await api_red_rubros()
    except Exception as e:  # sin reportes todavía, o dañados: se arma en el primer pedido
        logger.warning(f"Red organismo-rubro sin precalentar: {e}")

# ── App ──────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Monitor XAI - Ph.D. Monteverde",
    description="Algoritmos contra la Corrupción",
    version="1.0.0",
    lifespan=lifespan,
)
CORS_ORIGINS = [o.strip() for o in os.getenv(
    "CORS_ORIGINS",
    "https://comprar.ecosistematransparencia.com.ar,https://gobbocomprartgn-production.up.railway.app"
).split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

DATA_DIR = "/app/data" if os.path.exists("/app") else "data"
os.makedirs(DATA_DIR, exist_ok=True)
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")
_df_cache = None
_red_cache = None  # (firma de los reportes, red): se rehace cuando aparece un reporte nuevo
_df_cache_archivo = None  # reporte del que salió el cache: si aparece uno más nuevo, se descarta

# ── MEACI URL (Monitor Internacional) ───────────────────────────────────────
# Antes apuntaba a mapatransparencia-production y a /api/cruce-cuit, que no existen
# (404): el cruce con sanciones internacionales nunca devolvía nada. Desde el
# 03/11/2026 la dirección de Railway también está dada de baja (404 para todo):
# se usa el dominio propio.
MEACI_URL = os.getenv("MEACI_URL", "https://meaci.ecosistematransparencia.com.ar").rstrip("/")

# ── DB helpers ───────────────────────────────────────────────────────────────
async def get_db() -> Optional[asyncpg.Pool]:
    return db_pool

async def init_db(pool: asyncpg.Pool):
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS donation_events (
                id           SERIAL PRIMARY KEY,
                event_type   TEXT        NOT NULL,
                country      TEXT,
                currency     TEXT,
                ip_hash      TEXT,
                referrer     TEXT,
                ga_client_id TEXT,
                user_agent   TEXT,
                created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
            CREATE INDEX IF NOT EXISTS idx_donation_events_created
                ON donation_events(created_at);
            CREATE INDEX IF NOT EXISTS idx_donation_events_type
                ON donation_events(event_type);
        """)
    # Crear tablas de reportes diarios
    try:
        from db_reportes import _init_tables
        await _init_tables(pool)
    except Exception as e:
        logger.warning(f"⚠️  No se pudieron crear tablas de reportes: {e}")

# ── Schemas ──────────────────────────────────────────────────────────────────
class DonationEvent(BaseModel):
    event_type:   str
    country:      Optional[str] = None
    currency:     Optional[str] = None
    ga_client_id: Optional[str] = None
    referrer:     Optional[str] = None

def hash_ip(ip: str) -> str:
    return hashlib.sha256(ip.encode()).hexdigest()[:16]

# ── Helpers ──────────────────────────────────────────────────────────────────
_FECHA_ARCHIVO_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")

def _fecha_de_archivo(ruta):
    """
    Extrae la fecha del nombre del archivo (reporte_YYYY-MM-DD.xlsx).
    NO usar os.path.getmtime() aca: git no preserva la fecha del commit como
    mtime, asi que en la imagen de Docker (checkout + COPY) los ~140 reportes
    historicos quedan todos con el mismo timestamp de build (o un orden de
    filesystem no determinista), y ordenar por mtime devuelve un archivo
    practicamente al azar como "ultimo reporte" en lugar del mas reciente.
    """
    m = _FECHA_ARCHIVO_RE.search(os.path.basename(ruta))
    if m:
        try:
            return datetime.strptime(m.group(1), "%Y-%m-%d")
        except ValueError:
            pass
    return datetime.min

def buscar_todos_los_xlsx(base_dir):
    archivos = []
    for root, dirs, files in os.walk(base_dir):
        for f in files:
            if f.startswith("reporte_202") and f.endswith(".xlsx"):
                archivos.append(os.path.join(root, f))
    archivos.sort(key=_fecha_de_archivo, reverse=True)
    return archivos

def etiqueta_archivo(ruta):
    partes = ruta.replace("\\", "/").split("/")
    return f"{partes[-2]} / {partes[-1]}" if len(partes) >= 3 else partes[-1]

def leer_hoja(ruta, hojas_preferidas):
    try:
        xl = pd.ExcelFile(ruta)
        hoja = next((h for h in hojas_preferidas if h in xl.sheet_names), None)
        if not hoja:
            return []
        # dtype=str: si no, los CUIT sin guiones se leen como número ("30715935577.0")
        # y fallan el cruce con MEACI y la validación de dígito verificador.
        df = xl.parse(hoja, dtype=str).fillna("")
        return [normalizar_fila(f) for f in df.to_dict(orient="records")]
    except Exception as e:
        print(f"Error leyendo {ruta}: {e}")
        return []

def cargar_ultimo_reporte():
    global _df_cache
    archivos = buscar_todos_los_xlsx(DATA_DIR)
    ultimo = archivos[0] if archivos else None
    # El cache (de POST /api/analisis) vale solo mientras no aparezca un reporte más nuevo;
    # antes quedaba fijo en el dashboard hasta el próximo reinicio.
    if _df_cache is not None and not _df_cache.empty and _df_cache_archivo == ultimo:
        return _df_cache
    if not archivos:
        return pd.DataFrame()
    try:
        xl = pd.ExcelFile(archivos[0])
        # Prioridad: hoja con datos XAI → flujo cruzado → cualquiera
        hojas = ["⚠️ Riesgo Licitatorio", "🚨 Flujo Completo", "🔗 Flujo Cruzado", "Sheet1"]
        hoja = next((h for h in hojas if h in xl.sheet_names), xl.sheet_names[0])
        return normalizar_df(xl.parse(hoja))
    except Exception as e:
        print(f"Error cargando reporte: {e}")
        return pd.DataFrame()

def set_cache(df):
    global _df_cache, _df_cache_archivo
    _df_cache = df
    archivos = buscar_todos_los_xlsx(DATA_DIR)
    _df_cache_archivo = archivos[0] if archivos else None

def guardar_excels_con_fecha(df_cruce, df_adj, df_licit, df_comprar, df_tgn, fecha_str):
    from analisis import analizar_adjudicaciones
    mes_str = fecha_str[:7]
    carpeta = os.path.join(DATA_DIR, mes_str)
    os.makedirs(carpeta, exist_ok=True)
    df_cruce_con_riesgo = pd.DataFrame()
    if not df_cruce.empty:
        try:
            df_cruce_con_riesgo = analizar_adjudicaciones(df_cruce, df_tgn)
        except Exception:
            df_cruce_con_riesgo = df_cruce.copy()
    archivo1 = os.path.join(carpeta, f"reporte_{fecha_str}.xlsx")
    with pd.ExcelWriter(archivo1, engine="openpyxl") as writer:
        df_out = df_cruce_con_riesgo if not df_cruce_con_riesgo.empty else df_cruce
        if not df_out.empty:
            df_out.to_excel(writer, sheet_name="🚨 Flujo Completo", index=False)
        if not df_adj.empty:
            df_adj.to_excel(writer, sheet_name="🏆 Adjudicaciones", index=False)
        if not df_licit.empty:
            df_licit.to_excel(writer, sheet_name="📰 BORA Licitaciones", index=False)
        if not df_comprar.empty:
            df_comprar.to_excel(writer, sheet_name="🛒 Comprar", index=False)
        if not df_tgn.empty:
            df_tgn.to_excel(writer, sheet_name="💰 TGN", index=False)
    archivo2 = os.path.join(carpeta, f"flujo_licitaciones_{fecha_str}.xlsx")
    with pd.ExcelWriter(archivo2, engine="openpyxl") as writer:
        if not df_adj.empty:
            df_con_cuit = df_adj[df_adj["cuit_proveedor"].astype(bool)].copy()
            if not df_con_cuit.empty:
                df_con_cuit.to_excel(writer, sheet_name="✅ Adjudicados con CUIT", index=False)
        df_flujo = df_cruce_con_riesgo if not df_cruce_con_riesgo.empty else df_cruce
        if not df_flujo.empty:
            df_flujo.to_excel(writer, sheet_name="🔗 Flujo Cruzado", index=False)
        if not df_comprar.empty:
            df_comprar.to_excel(writer, sheet_name="⏳ Licitaciones Abiertas", index=False)
    return archivo1, archivo2

# ── Páginas ──────────────────────────────────────────────────────────────────
def _aviso_bora(link) -> str:
    """Identificador del aviso del Boletín Oficial cuando no hay proceso de COMPR.AR."""
    m = re.search(r"/detalleAviso/\w+/([0-9A-Za-z]+)", str(link or ""))
    return f"Aviso BORA {m.group(1)}" if m else "—"


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    archivos = buscar_todos_los_xlsx(DATA_DIR)
    df = cargar_ultimo_reporte()

    # ── Leer de PostgreSQL solo si no hay reportes en disco ──────────────────
    # El dashboard muestra el ÚLTIMO reporte (así lo documenta el manual). La base
    # guarda totales acumulados de todos los días cargados: si se usara siempre,
    # el dashboard cambiaría de significado apenas se cargara un día en ella.
    if db_pool and not archivos:
        try:
            from db_reportes import get_stats_globales, get_flujo_reciente, get_ultimo_reporte
            stats   = await get_stats_globales(db_pool)
            flujo   = await get_flujo_reciente(db_pool, limit=50)
            rep_db  = await get_ultimo_reporte(db_pool)
            if stats and stats.get("total_procesos"):
                total       = int(stats.get("total_procesos") or 0)
                alto_riesgo = int(stats.get("total_alto") or 0)
                indice_prom = round(float(stats.get("indice_prom_global") or 0), 2)
                ultimo_dia  = str(stats.get("ultimo_dia", ""))
                tipo_counts   = {}
                riesgo_counts = {}
                tabla = []
                if flujo:
                    from collections import Counter
                    tipo_counts   = dict(Counter(r["tipo_proceso_bora"] for r in flujo if r.get("tipo_proceso_bora")))
                    riesgo_counts = dict(Counter(r["nivel_riesgo_licit"] for r in flujo if r.get("nivel_riesgo_licit")))
                    for r in flujo[:50]:
                        tabla.append({
                            "nro_proceso":               r.get("id", ""),
                            "detalle":                   r.get("organismo_contratante", "n/a"),
                            "tipo_decision":             r.get("tipo_proceso_bora", "n/a"),
                            "indice_fenomeno_corruptivo": r.get("indice_riesgo_licit", 0),
                            "nivel_riesgo_teorico":      r.get("nivel_riesgo_licit", "Bajo"),
                        })
                ga_id = os.getenv("GA_MEASUREMENT_ID", "")
                return templates.TemplateResponse(request, "dashboard.html", {
                    "total":          total,
                    "indice_prom":    indice_prom,
                    "alto_riesgo":    alto_riesgo,
                    "total_reportes": int(stats.get("dias_con_datos") or 0),
                    "tipo_counts":    tipo_counts,
                    "riesgo_counts":  riesgo_counts,
                    "tabla":          tabla,
                    "sin_datos":      total == 0,
                    "ultimo_reporte": ultimo_dia or (etiqueta_archivo(archivos[0]) if archivos else "Sin datos"),
                    "ga_id":          ga_id,
                })
        except Exception as e:
            logger.warning(f"⚠️ Error leyendo DB para dashboard: {e}")
    # ── Fallback: leer desde xlsx ────────────────────────────────────────────
    total = len(df) if not df.empty else 0

    # Detectar qué columnas tiene el DataFrame según la hoja leída
    tiene_xai   = not df.empty and "indice_fenomeno_corruptivo" in df.columns
    tiene_licit = not df.empty and "indice_riesgo_licit" in df.columns

    # Índice promedio
    if tiene_xai:
        indice_prom = round(pd.to_numeric(df["indice_fenomeno_corruptivo"], errors="coerce").mean(), 2)
    elif tiene_licit:
        indice_prom = round(pd.to_numeric(df["indice_riesgo_licit"], errors="coerce").mean(), 2)
    else:
        indice_prom = 0
    if isinstance(indice_prom, float) and pd.isna(indice_prom):
        indice_prom = 0

    # Alertas alto riesgo
    if tiene_xai and "nivel_riesgo_teorico" in df.columns:
        alto_riesgo = int(len(df[df["nivel_riesgo_teorico"] == "Alto"]))
    elif tiene_licit and "nivel_riesgo_licit" in df.columns:
        alto_riesgo = int(len(df[df["nivel_riesgo_licit"] == "Alto"]))
    else:
        alto_riesgo = 0

    # Distribución por tipo (gráfico barras)
    if tiene_xai and "tipo_decision" in df.columns:
        tipo_counts = df["tipo_decision"].value_counts().to_dict()
    elif tiene_licit and "tipo_proceso_bora" in df.columns:
        tipo_counts = df["tipo_proceso_bora"].fillna("Sin tipo").value_counts().to_dict()
    elif not df.empty and "alerta" in df.columns:
        tipo_counts = df["alerta"].value_counts().to_dict()
    else:
        tipo_counts = {}

    # Distribución por nivel de riesgo (gráfico dona)
    if tiene_xai and "nivel_riesgo_teorico" in df.columns:
        riesgo_counts = df["nivel_riesgo_teorico"].value_counts().to_dict()
    elif tiene_licit and "nivel_riesgo_licit" in df.columns:
        riesgo_counts = df["nivel_riesgo_licit"].value_counts().to_dict()
    else:
        riesgo_counts = {}

    # Tabla del dashboard
    tabla = []
    if not df.empty:
        if tiene_xai:
            cols = ["nro_proceso", "detalle", "tipo_decision",
                    "indice_fenomeno_corruptivo", "nivel_riesgo_teorico"]
            tabla = df[[c for c in cols if c in df.columns]].head(50).fillna("n/a").to_dict(orient="records")
        else:
            # fillna(""): las celdas vacías del Excel llegaban como NaN y la tabla mostraba "nan"
            for _, row in df.head(50).fillna("").iterrows():
                tabla.append({
                    "nro_proceso":                row.get("nro_proceso_comprar") or row.get("aviso_id") or _aviso_bora(row.get("link_bora")),
                    "detalle":                    row.get("organismo_contratante") or row.get("beneficiario_tgn") or "n/a",
                    "tipo_decision":              row.get("tipo_proceso_bora") or row.get("alerta") or "n/a",
                    "indice_fenomeno_corruptivo":  row.get("indice_riesgo_licit") or row.get("score_riesgo_licit") or 0,
                    "nivel_riesgo_teorico":        row.get("nivel_riesgo_licit") or "Bajo",
                })

    ga_id = os.getenv("GA_MEASUREMENT_ID", "")
    return templates.TemplateResponse(request, "dashboard.html", {
        "total":          total,
        "indice_prom":    indice_prom,
        "alto_riesgo":    alto_riesgo,
        "total_reportes": len(archivos),
        "tipo_counts":    tipo_counts,
        "riesgo_counts":  riesgo_counts,
        "tabla":          tabla,
        "sin_datos":      df.empty,
        "ultimo_reporte": etiqueta_archivo(archivos[0]) if archivos else "Sin reportes — use Carga de Datos",
        "ga_id":          ga_id,
    })

@app.get("/analisis-vivo", response_class=HTMLResponse)
async def analisis_vivo(request: Request):
    return templates.TemplateResponse(request, "analisis.html")

@app.get("/documentacion", response_class=HTMLResponse)
async def documentacion(request: Request):
    from analisis import MATRIZ_TEORICA
    escenarios = [{"nombre": k, "transferencia": v["transferencia"], "peso": v["peso"]}
                  for k, v in MATRIZ_TEORICA.items()]
    ga_id = os.getenv("GA_MEASUREMENT_ID", "")
    return templates.TemplateResponse(request, "documentacion.html", {
        "escenarios": escenarios, "ga_id": ga_id,
    })

@app.get("/licitaciones", response_class=HTMLResponse)
async def licitaciones(request: Request):
    ga_id = os.getenv("GA_MEASUREMENT_ID", "")
    return templates.TemplateResponse(request, "licitaciones.html", {"ga_id": ga_id})

@app.get("/api/red-rubros")
async def api_red_rubros():
    """Grafo de información: organismo <-> rubro de los avisos de licitación del BORA (solo cifras)."""
    from fastapi.concurrency import run_in_threadpool
    global _red_cache
    f = red_rubros.firma(DATA_DIR)
    if _red_cache is None or _red_cache[0] != f:
        _red_cache = (f, await run_in_threadpool(red_rubros.generar, DATA_DIR))
    if not _red_cache[1]["nodos"]:
        raise HTTPException(status_code=404, detail="Todavía no hay avisos de licitación guardados.")
    return _red_cache[1]

@app.get("/red", response_class=HTMLResponse)
async def pagina_red():
    with open(os.path.join("templates", "red_rubros.html"), encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.get("/manual", response_class=HTMLResponse)
async def manual(request: Request):
    """Manual de usuario en línea, con pestañas Español/English (ver también /api/descargar-manual-es|en).
    Se genera con tools/generar_manual.py desde docs/manual/*.md; el anterior queda en /manual-anterior."""
    return templates.TemplateResponse(request, "manual_v2.html")

@app.get("/manual-anterior", response_class=HTMLResponse)
async def manual_anterior(request: Request):
    return templates.TemplateResponse(request, "manual.html")

# ── API Status ───────────────────────────────────────────────────────────────
@app.get("/api/status")
def status():
    archivos = buscar_todos_los_xlsx(DATA_DIR)
    df = cargar_ultimo_reporte()
    ultimo_reporte = None
    if archivos:
        nombre = os.path.basename(archivos[0])
        ultimo_reporte = nombre.replace("reporte_", "").replace(".xlsx", "")
    alto_riesgo = 0
    total_contratos = 0
    if not df.empty:
        total_contratos = len(df)
        if "nivel_riesgo_teorico" in df.columns:
            alto_riesgo = int(len(df[df["nivel_riesgo_teorico"] == "Alto"]))
    return {
        "servicio": "gob_bo_comprar_tgn",
        "version": "1.0.0",
        "status": "activo",
        "ultimo_reporte": ultimo_reporte,
        "total_contratos": total_contratos,
        "alertas_alto_riesgo": alto_riesgo,
        "reportes_en_disco": len(archivos),
        "mapa_transparencia": "https://mapa.ecosistematransparencia.com.ar",
    }

@app.get("/api/frescura")
def frescura():
    """Ficha de frescura (formato común del ecosistema, ver frescura.py): de
    dónde sale cada dato, qué período cubre, cuándo se cargó y si está atrasado."""
    from frescura import evaluar

    archivos = buscar_todos_los_xlsx(DATA_DIR)
    ultimo = os.path.basename(archivos[0]).replace("reporte_", "").replace(".xlsx", "") if archivos else None
    return evaluar("comprar", [
        {"id": "reportes", "dato": "Reporte diario de licitaciones y contratos", "fuente": "Boletín Oficial · COMPR.AR · TGN",
         "periodo": f"hasta {ultimo}" if ultimo else "sin reportes", "periodo_fin": ultimo, "ultima_carga": ultimo,
         "frecuencia": "días hábiles", "max_dias_carga": 5,
         "nota": f"{len(archivos)} reportes guardados."},
    ])


@app.get("/api/reportes")
def listar_reportes():
    archivos = buscar_todos_los_xlsx(DATA_DIR)
    return {"total": len(archivos), "reportes": [etiqueta_archivo(r) for r in archivos]}

@app.get("/api/dias-disponibles")
def dias_disponibles():
    inicio = datetime(2026, 2, 23).date()
    hoy    = datetime.strptime(hoy_ar_str(), "%Y-%m-%d").date()
    dias_todos = []
    dia = inicio
    while dia <= hoy:
        dias_todos.append(dia.strftime("%Y-%m-%d"))
        dia += timedelta(days=1)
    dias_con_datos = []
    for d in dias_todos:
        carpeta = os.path.join(DATA_DIR, d[:7])
        if os.path.exists(os.path.join(carpeta, f"reporte_{d}.xlsx")) or \
           os.path.exists(os.path.join(carpeta, f"flujo_licitaciones_{d}.xlsx")):
            dias_con_datos.append(d)
    return {"dias_todos": dias_todos, "dias": dias_con_datos,
            "total_dias": len(dias_todos), "con_datos": len(dias_con_datos)}

@app.get("/api/licitaciones/datos")
async def datos_licitaciones(fecha: str = None):
    if fecha:
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
            fecha_str = fecha
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato inválido. Use YYYY-MM-DD")
    else:
        archivos = buscar_todos_los_xlsx(DATA_DIR)
        if not archivos:
            return {"fecha": None, "flujo": [], "bora_licitaciones": [],
                    "bora_adjudicaciones": [], "comprar": [], "tgn": [], "sin_datos": True}
        fecha_str = os.path.basename(archivos[0]).replace("reporte_", "").replace(".xlsx", "")
    carpeta = os.path.join(DATA_DIR, fecha_str[:7])
    reporte = os.path.join(carpeta, f"reporte_{fecha_str}.xlsx")
    flujo   = os.path.join(carpeta, f"flujo_licitaciones_{fecha_str}.xlsx")
    if not os.path.exists(reporte) and not os.path.exists(flujo):
        return {"fecha": fecha_str, "flujo": [], "bora_licitaciones": [],
                "bora_adjudicaciones": [], "comprar": [], "tgn": [], "sin_datos": True}
    flujo_data   = leer_hoja(reporte, ["🚨 Flujo Completo", "🔗 Flujo Cruzado"]) if os.path.exists(reporte) else []
    bora_licit   = leer_hoja(reporte, ["📰 BORA Licitaciones"])                  if os.path.exists(reporte) else []
    bora_adj     = leer_hoja(reporte, ["🏆 Adjudicaciones"])                     if os.path.exists(reporte) else []
    comprar_data = leer_hoja(reporte, ["🛒 Comprar"])                            if os.path.exists(reporte) else []
    tgn_data     = leer_hoja(reporte, ["💰 TGN"])                                if os.path.exists(reporte) else []
    if not comprar_data and os.path.exists(flujo):
        comprar_data = leer_hoja(flujo, ["⏳ Licitaciones Abiertas"])
    # Hay días sin bajada de Comprar.gob.ar: en la vista actual se muestra la
    # última que hubo, con su fecha, en vez de una tabla vacía.
    comprar_fecha = fecha_str if comprar_data else None
    if not comprar_data and not fecha:
        for anterior in buscar_todos_los_xlsx(DATA_DIR)[1:15]:
            comprar_data = leer_hoja(anterior, ["🛒 Comprar"])
            if comprar_data:
                comprar_fecha = os.path.basename(anterior).replace("reporte_", "").replace(".xlsx", "")
                break
    if not bora_adj and os.path.exists(flujo):
        bora_adj = leer_hoja(flujo, ["✅ Adjudicados con CUIT"])

    # ── Cruce MEACI: consulta CUITs de adjudicaciones contra sanciones internacionales ──
    meaci_alertas = {}
    cuits_adj = list({r.get("cuit_proveedor", "") for r in bora_adj if r.get("cuit_proveedor", "")})
    if cuits_adj:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                r_meaci = await client.get(
                    f"{MEACI_URL}/api/cruce-cuits-bulk",
                    params={"cuits": ",".join(cuits_adj[:50])}
                )
                if r_meaci.status_code == 200:
                    meaci_alertas = r_meaci.json().get("alertas", {})
        except Exception:
            pass  # MEACI no disponible — no bloquea el endpoint

    return {
        "fecha": fecha_str, "flujo": flujo_data, "bora_licitaciones": bora_licit,
        "bora_adjudicaciones": bora_adj, "comprar": comprar_data, "tgn": tgn_data,
        "sin_datos": False,
        "meaci_alertas": meaci_alertas,
        "comprar_fecha": comprar_fecha,
        "totales": {
            "flujo": len(flujo_data), "licit": len(bora_licit),
            "adj": len(bora_adj), "comprar": len(comprar_data), "tgn": len(tgn_data),
            "meaci_alertas": len(meaci_alertas),
        },
    }

@app.post("/api/analisis")
def ejecutar_analisis():
    try:
        import diario
        from analisis import analizar_boletin
        df_nuevo = diario.extraer_comprar()
        if df_nuevo is None or df_nuevo.empty:
            raise HTTPException(status_code=404, detail="No se pudieron obtener datos del portal.")
        df_nuevo = df_nuevo.copy()
        df_nuevo["detalle"] = df_nuevo.get("nombre_proceso", "")  # analizar_boletin lee "detalle"
        df_res, path_excel, _ = analizar_boletin(df_nuevo)
        set_cache(df_res)
        return {"status": "ok", "reporte": os.path.basename(path_excel) if path_excel else "guardado_en_memoria",
                "total_procesos": len(df_res),
                "indice_promedio": round(df_res["indice_fenomeno_corruptivo"].mean(), 2) if not df_res.empty else 0}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/marco-teorico")
def marco_teorico():
    from analisis import MATRIZ_TEORICA
    return {"escenarios": [{"escenario": k, "transferencia": v.get("transferencia")}
                            for k, v in MATRIZ_TEORICA.items()]}

@app.get("/api/descargar-articulo")
def descargar_articulo():
    from fastapi.responses import FileResponse
    ruta = "articulo_monteverde_español.docx"
    if not os.path.exists(ruta):
        raise HTTPException(status_code=404, detail="Artículo no disponible")
    return FileResponse(path=ruta, filename="articulo_monteverde_español.docx",
                        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

@app.get("/api/descargar-instructivo")
def descargar_instructivo():
    from fastapi.responses import FileResponse
    ruta = "instructivo_dashboard.docx"
    if not os.path.exists(ruta):
        raise HTTPException(status_code=404, detail="Instructivo no disponible")
    return FileResponse(path=ruta, filename="Instructivo_Monitor_XAI.docx",
                        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

@app.get("/api/descargar-manual-es")
def descargar_manual_es():
    from fastapi.responses import FileResponse
    ruta = "Monitor_XAI_Manual_ES_v2.docx"
    if not os.path.exists(ruta):
        raise HTTPException(status_code=404, detail="Manual en español no disponible")
    return FileResponse(path=ruta, filename="Monitor_XAI_Manual_ES.docx",
                        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

@app.get("/api/descargar-manual-en")
def descargar_manual_en():
    from fastapi.responses import FileResponse
    ruta = "Monitor_XAI_Manual_EN_v2.docx"
    if not os.path.exists(ruta):
        raise HTTPException(status_code=404, detail="Manual not available")
    return FileResponse(path=ruta, filename="Monitor_XAI_Manual_EN.docx",
                        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")

import threading

# ── Estado del análisis en background ────────────────────────────────────────
# El scraping (BORA + Comprar + TGN) puede tardar varios minutos en el peor
# caso, y el proxy/edge de Railway corta las requests HTTP de los clientes
# bastante antes de eso (~87s observado), devolviendo un 502 con cuerpo de
# texto plano "upstream error" que el frontend no puede parsear como JSON.
# Para evitarlo, el análisis corre en un hilo de background: el POST
# devuelve enseguida y el frontend sondea /api/licitaciones/estado.
_analisis_job = {"corriendo": False, "fecha": None, "resultado": None, "error": None, "iniciado_en": None}
_analisis_lock = threading.Lock()
# Cada análisis en vivo baja ~60 PDFs del BORA: se limita a uno cada 10 minutos.
EJECUTAR_ESPERA_SEG = int(os.getenv("EJECUTAR_ESPERA_SEG", "600"))

def _ejecutar_pipeline_licitaciones(fecha_str: str) -> dict:
        from diario import (extraer_bora_licitaciones, extraer_bora_adjudicaciones,
                            extraer_comprar, extraer_pagos_tgn, cruzar_fuentes)
        # El BORA se consulta para la fecha pedida (antes se bajaba siempre la edición
        # de hoy y se guardaba con la fecha elegida). Comprar y TGN solo tienen el
        # estado actual, así que para días pasados no se mezclan.
        df_bora    = extraer_bora_licitaciones(fecha_str)
        if df_bora.empty:
            raise RuntimeError(f"El BORA no tiene avisos de la Sección Tercera para {fecha_str} (feriado, fin de semana o sitio caído).")
        df_adj     = extraer_bora_adjudicaciones(df_bora)
        df_licit   = (df_bora[df_bora["es_adjudicacion"] == False].copy().reset_index(drop=True)
                      if not df_bora.empty else pd.DataFrame())
        es_hoy     = fecha_str == hoy_ar_str()
        df_comprar = extraer_comprar() if es_hoy else pd.DataFrame()
        df_tgn     = extraer_pagos_tgn() if es_hoy else pd.DataFrame()
        df_cruce   = cruzar_fuentes(df_adj, df_comprar, df_tgn)
        if not df_cruce.empty:
            from analisis import analizar_adjudicaciones
            df_cruce = analizar_adjudicaciones(df_cruce, df_tgn)
        archivo1, archivo2 = guardar_excels_con_fecha(df_cruce, df_adj, df_licit, df_comprar, df_tgn, fecha_str)
        con_cuit       = int(df_adj["cuit_proveedor"].astype(bool).sum()) if not df_adj.empty else 0
        flujo_completo = (int((df_cruce["alerta"] == "🚨 FLUJO COMPLETO: BORA→COMPRAR→TGN").sum())
                          if not df_cruce.empty else 0)
        riesgo_alto  = int((df_cruce["nivel_riesgo_licit"] == "Alto").sum())  if "nivel_riesgo_licit" in df_cruce.columns else 0
        riesgo_medio = int((df_cruce["nivel_riesgo_licit"] == "Medio").sum()) if "nivel_riesgo_licit" in df_cruce.columns else 0
        # ── Persistir en PostgreSQL (si la app tiene base configurada) ────────
        if db_pool:
            try:
                import asyncio as _asyncio
                from db_reportes import (
                    _init_tables, _guardar_reporte, _guardar_flujo,
                    _guardar_bora, _guardar_comprar
                )
                indice_prom = 0.0
                if not df_cruce.empty and "indice_riesgo_licit" in df_cruce.columns:
                    indice_prom = round(float(pd.to_numeric(
                        df_cruce["indice_riesgo_licit"], errors="coerce").mean() or 0), 2)
                resumen_db = {
                    "total_licit":    len(df_licit),
                    "total_adj":      len(df_adj),
                    "adj_con_cuit":   con_cuit,
                    "total_comprar":  len(df_comprar),
                    "total_tgn":      len(df_tgn),
                    "total_cruce":    len(df_cruce),
                    "flujo_completo": flujo_completo,
                    "riesgo_alto":    riesgo_alto,
                    "riesgo_medio":   riesgo_medio,
                    "riesgo_bajo":    int((df_cruce["nivel_riesgo_licit"] == "Bajo").sum())
                                      if not df_cruce.empty and "nivel_riesgo_licit" in df_cruce.columns else 0,
                    "indice_promedio": indice_prom,
                }
                # Este código corre en un hilo con su propio event loop (asyncio.run):
                # asyncpg no admite usar ahí el db_pool de la app, que pertenece al
                # loop de uvicorn. Por eso se abre un pool propio y se cierra al final.
                async def _persistir():
                    pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=2)
                    try:
                        await _init_tables(pool)
                        await _guardar_reporte(pool, fecha_str, resumen_db)
                        if not df_cruce.empty:
                            await _guardar_flujo(pool, fecha_str, df_cruce)
                        if not df_bora.empty:
                            await _guardar_bora(pool, fecha_str, df_bora)
                        if not df_comprar.empty:
                            await _guardar_comprar(pool, fecha_str, df_comprar)
                    finally:
                        await pool.close()
                _asyncio.run(_persistir())
                logger.info(f"✅ Datos {fecha_str} persistidos en PostgreSQL")
            except Exception as _e:
                logger.warning(f"⚠️  DB no disponible (xlsx guardados igualmente): {_e}")
        else:
            logger.warning("⚠️  db_pool no disponible — datos solo en xlsx")
        return {
            "status": "ok", "fecha": fecha_str,
            "licitaciones_bora": len(df_licit), "adjudicaciones": len(df_adj),
            "adjudicaciones_con_cuit": con_cuit, "comprar": len(df_comprar),
            "tgn": len(df_tgn), "flujo_cruzado": len(df_cruce),
            "flujo_completo": flujo_completo, "riesgo_alto": riesgo_alto, "riesgo_medio": riesgo_medio,
            "archivo_reporte": os.path.basename(archivo1), "archivo_flujo": os.path.basename(archivo2),
        }

@app.post("/api/licitaciones/ejecutar")
def ejecutar_licitaciones(fecha: str = None):
    if fecha:
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
            fecha_str = fecha
        except ValueError:
            raise HTTPException(status_code=400, detail="Formato de fecha inválido. Use YYYY-MM-DD")
    else:
        fecha_str = hoy_ar_str()

    with _analisis_lock:
        ultimo = _analisis_job.get("terminado_en")
        if ultimo and (datetime.now() - ultimo).total_seconds() < EJECUTAR_ESPERA_SEG and not _analisis_job["error"]:
            faltan = int(EJECUTAR_ESPERA_SEG - (datetime.now() - ultimo).total_seconds())
            return JSONResponse(status_code=429, content={
                "status": "espera",
                "detail": f"Se ejecutó un análisis hace poco. Probá de nuevo en {max(faltan // 60, 1)} min.",
            })
        if _analisis_job["corriendo"]:
            return JSONResponse(status_code=409, content={
                "status": "en_progreso",
                "detail": f"Ya hay un análisis en curso (iniciado para el día {_analisis_job['fecha']}). Esperá a que termine.",
                "fecha": _analisis_job["fecha"],
            })
        _analisis_job.update({
            "corriendo": True, "fecha": fecha_str, "resultado": None, "error": None,
            "iniciado_en": datetime.now().isoformat(),
        })

    def _correr_en_background():
        try:
            resultado = _ejecutar_pipeline_licitaciones(fecha_str)
            with _analisis_lock:
                _analisis_job.update({"corriendo": False, "resultado": resultado, "error": None,
                                      "terminado_en": datetime.now()})
        except Exception as e:
            logger.exception("❌ Error ejecutando el análisis de licitaciones en background")
            with _analisis_lock:
                _analisis_job.update({"corriendo": False, "resultado": None, "error": str(e)})

    threading.Thread(target=_correr_en_background, daemon=True).start()
    return JSONResponse(status_code=202, content={"status": "iniciado", "fecha": fecha_str})

@app.get("/api/licitaciones/estado")
def estado_licitaciones():
    with _analisis_lock:
        d = dict(_analisis_job)
        d.pop("terminado_en", None)
        return d

# ── API Donaciones ───────────────────────────────────────────────────────────
@app.post("/api/donation-event")
async def record_donation_event(
    event: DonationEvent,
    request: Request,
    db: asyncpg.Pool = Depends(get_db),
):
    ip_hash = hash_ip(request.client.host if request.client else "unknown")
    ua = request.headers.get("user-agent", "")[:200]
    if db:
        try:
            async with db.acquire() as conn:
                await conn.execute("""
                    INSERT INTO donation_events
                        (event_type, country, currency, ip_hash, referrer, ga_client_id, user_agent)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                """, event.event_type, event.country, event.currency, ip_hash,
                    event.referrer or str(request.headers.get("referer", "")),
                    event.ga_client_id, ua)
        except Exception as e:
            logger.error(f"DB insert error: {e}")
    ga_api_secret  = os.getenv("GA_API_SECRET", "")
    ga_measurement = os.getenv("GA_MEASUREMENT_ID", "")
    if ga_api_secret and ga_measurement and event.ga_client_id:
        try:
            async with httpx.AsyncClient(timeout=3) as client:
                await client.post(
                    f"https://www.google-analytics.com/mp/collect"
                    f"?measurement_id={ga_measurement}&api_secret={ga_api_secret}",
                    json={"client_id": event.ga_client_id, "events": [{
                        "name": f"donation_{event.event_type}",
                        "params": {"country": event.country or "", "currency": event.currency or ""},
                    }]},
                )
        except Exception as e:
            logger.warning(f"GA4 MP error: {e}")
    return {"status": "ok"}

@app.get("/api/donation-stats")
async def donation_stats(
    x_admin_key: str = Header(default=""),
    db: asyncpg.Pool = Depends(get_db),
):
    if not ADMIN_KEY or x_admin_key != ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Acceso denegado")
    if not db:
        return {"error": "Base de datos no disponible"}
    async with db.acquire() as conn:
        total       = await conn.fetchval("SELECT COUNT(*) FROM donation_events")
        by_event    = await conn.fetch("SELECT event_type, COUNT(*) as n FROM donation_events GROUP BY event_type ORDER BY n DESC")
        by_country  = await conn.fetch("SELECT country, COUNT(*) as n FROM donation_events WHERE country IS NOT NULL GROUP BY country ORDER BY n DESC")
        by_currency = await conn.fetch("SELECT currency, COUNT(*) as n FROM donation_events WHERE currency IS NOT NULL GROUP BY currency ORDER BY n DESC")
        daily       = await conn.fetch("SELECT DATE(created_at AT TIME ZONE 'America/Argentina/Buenos_Aires') as day, COUNT(*) as n FROM donation_events GROUP BY day ORDER BY day DESC LIMIT 30")
    return {
        "total_events": total,
        "by_event_type": [dict(r) for r in by_event],
        "by_country": [dict(r) for r in by_country],
        "by_currency": [dict(r) for r in by_currency],
        "daily_last_30": [{"day": str(r["day"]), "n": r["n"]} for r in daily],
    }

# ── MEACI: Cruce Internacional de CUIT ───────────────────────────────────────

@app.get("/api/cruce-cuit")
async def cruce_cuit(cuit: str):
    """Consulta si un CUIT está sancionado internacionalmente (vía MEACI)."""
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            r = await client.get(f"{MEACI_URL}/api/empresas/cuit/{cuit}")
            if r.status_code == 200:
                return {"cuit": cuit, "sancionado": True, "fuente": "MEACI", "empresa": r.json()}
            # Un 404 con JSON es "CUIT no encontrado"; sin JSON, MEACI no está en esa
            # dirección (antes se mostraba como "sin coincidencias" para todos).
            if r.status_code == 404 and "json" in r.headers.get("content-type", ""):
                return {"cuit": cuit, "sancionado": False, "fuente": "MEACI", "detalle": "sin coincidencias"}
            return {"cuit": cuit, "sancionado": False, "fuente": "MEACI",
                    "error": f"MEACI no disponible (HTTP {r.status_code} en {MEACI_URL})"}
    except Exception as e:
        return {"cuit": cuit, "sancionado": False, "fuente": "MEACI", "error": f"MEACI no disponible: {e}"}

@app.get("/api/cruce-cuits-bulk")
async def cruce_cuits_bulk(cuits: str):
    """Consulta múltiples CUITs separados por coma. Retorna solo los sancionados."""
    lista = [c.strip() for c in cuits.split(",") if c.strip()][:50]  # máximo 50 por llamada
    alertas, error = {}, None
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(f"{MEACI_URL}/api/cruce-cuits-bulk", params={"cuits": ",".join(lista)})
            if r.status_code == 200:
                alertas = r.json().get("alertas", {})
            else:
                error = f"MEACI no disponible (HTTP {r.status_code} en {MEACI_URL})"
    except Exception as e:
        error = f"MEACI no disponible: {e}"
    resultado = {"alertas": alertas, "total_consultados": len(lista), "total_alertas": len(alertas)}
    if error:
        resultado["error"] = error  # sin esto, una falla se veía igual que "ninguna sanción"
    return resultado

# ── Validación de formato de CUIT (dígito verificador AFIP, local) ──────────

@app.get("/api/cuit/validar")
def cuit_validar(cuit: str):
    """
    Valida el FORMATO de un CUIT/CUIL (algoritmo real de dígito verificador
    módulo 11 de AFIP). No consulta ningún padrón externo: solo confirma si
    el número está bien formado, lo cual sirve para detectar CUITs mal
    extraídos de un aviso del Boletín Oficial. No devuelve razón social ni
    estado de inscripción real — eso requeriría el webservice oficial de
    AFIP con certificado digital, que este proyecto no integra.
    """
    from apis_oficiales import validar_cuit_api
    return validar_cuit_api(cuit)


@app.get("/api/cuit/validar-lote")
def cuit_validar_lote(cuits: str):
    """Valida el formato de varios CUITs separados por coma (ver /api/cuit/validar)."""
    from apis_oficiales import validar_cuit_api
    lista = [c.strip() for c in cuits.split(",") if c.strip()][:200]
    return {"resultados": [validar_cuit_api(c) for c in lista]}

# ── Agentic AI: segunda opinión de Claude sobre la matriz de reglas ─────────
class TextoAviso(BaseModel):
    texto: str
    clasificacion_reglas: Optional[str] = ""

class FilaRiesgo(BaseModel):
    organismo_contratante: Optional[str] = ""
    tipo_proceso_bora:     Optional[str] = ""
    monto_adjudicado_bora: Optional[str] = ""
    indicadores_riesgo:    Optional[str] = ""
    indice_riesgo_licit:   Optional[float] = 0
    nivel_riesgo_licit:    Optional[str] = ""
    etapa:                 Optional[str] = ""
    alerta:                Optional[str] = ""

# Límite de uso de la IA: cada consulta tiene costo. 3 usos por visitante (IP) por
# día y un tope diario total para todo el sitio. Se cuenta solo cuando la IA responde.
IA_LIMITE_POR_IP  = int(os.getenv("IA_LIMITE_POR_IP", "10"))
IA_LIMITE_GLOBAL  = int(os.getenv("IA_LIMITE_GLOBAL_DIA", "30"))
_ia_usos = {"dia": None, "por_ip": {}, "total": 0}
_ia_lock = threading.Lock()

def _ip_cliente(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for", "")
    return (fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "")) or "desconocida"

def _ia_reservar(request: Request):
    """Devuelve (ok, clave_ip, restantes). Reinicia los contadores cada día."""
    hoy = datetime.now(timezone.utc).date()
    ip = hash_ip(_ip_cliente(request))
    with _ia_lock:
        if _ia_usos["dia"] != hoy:
            _ia_usos.update({"dia": hoy, "por_ip": {}, "total": 0})
        usados = _ia_usos["por_ip"].get(ip, 0)
        if usados >= IA_LIMITE_POR_IP or _ia_usos["total"] >= IA_LIMITE_GLOBAL:
            return False, ip, 0
        _ia_usos["por_ip"][ip] = usados + 1
        _ia_usos["total"] += 1
        return True, ip, IA_LIMITE_POR_IP - usados - 1

def _ia_devolver(ip: str):
    with _ia_lock:
        if _ia_usos["por_ip"].get(ip, 0) > 0:
            _ia_usos["por_ip"][ip] -= 1
            _ia_usos["total"] = max(_ia_usos["total"] - 1, 0)

def _ia_con_limite(request: Request, fn):
    from agentic_ai import ia_disponible
    if not ia_disponible():
        return fn()  # responde "no disponible" sin consumir usos
    ok, ip, restantes = _ia_reservar(request)
    if not ok:
        return JSONResponse(status_code=429, content={
            "disponible": False,
            "motivo": f"Alcanzaste el límite de {IA_LIMITE_POR_IP} consultas con IA por día. Probá mañana.",
        })
    resultado = fn()
    if not resultado.get("disponible"):
        _ia_devolver(ip)  # si falló, no cuenta
    else:
        resultado["usos_restantes_hoy"] = restantes
    return resultado

@app.get("/api/ia/status")
def ia_status():
    from agentic_ai import ia_disponible
    return {"disponible": ia_disponible(), "limite_por_dia": IA_LIMITE_POR_IP}

@app.post("/api/ia/clasificar")
def ia_clasificar(payload: TextoAviso, request: Request):
    from agentic_ai import clasificar_aviso_ia
    return _ia_con_limite(request, lambda: clasificar_aviso_ia(payload.texto[:4000], payload.clasificacion_reglas or ""))

@app.post("/api/ia/explicar-riesgo")
def ia_explicar_riesgo(fila: FilaRiesgo, request: Request):
    from agentic_ai import explicar_riesgo_licitacion
    return _ia_con_limite(request, lambda: explicar_riesgo_licitacion(fila.model_dump()))

# ── Healthcheck ──────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "db": db_pool is not None, "ts": datetime.now(timezone.utc).isoformat()}

# ── Admin Dashboard ──────────────────────────────────────────────────────────
# Auth vía cookie httponly (no en query string, para no filtrar la clave en
# logs de acceso / header Referer). El login es un POST que setea la cookie
# y redirige a GET /admin sin parámetros en la URL.
ADMIN_COOKIE = "admin_session"

@app.post("/admin")
async def admin_login(key: str = Form(...)):
    resp = RedirectResponse(url="/admin", status_code=303)
    if ADMIN_KEY and key == ADMIN_KEY:
        resp.set_cookie(
            ADMIN_COOKIE, key,
            httponly=True, secure=True, samesite="strict", max_age=60 * 60 * 8,
        )
    return resp

@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    sesion = request.cookies.get(ADMIN_COOKIE, "")
    if not ADMIN_KEY or sesion != ADMIN_KEY:
        return templates.TemplateResponse(request, "admin.html", {
            "autenticado": False,
            "stats": None,
        })
    stats = None
    if db_pool:
        async with db_pool.acquire() as conn:
            total       = await conn.fetchval("SELECT COUNT(*) FROM donation_events")
            by_event    = await conn.fetch("SELECT event_type, COUNT(*) as n FROM donation_events GROUP BY event_type ORDER BY n DESC")
            by_country  = await conn.fetch("SELECT country, COUNT(*) as n FROM donation_events WHERE country IS NOT NULL GROUP BY country ORDER BY n DESC")
            by_currency = await conn.fetch("SELECT currency, COUNT(*) as n FROM donation_events WHERE currency IS NOT NULL GROUP BY currency ORDER BY n DESC")
            daily       = await conn.fetch("SELECT DATE(created_at AT TIME ZONE 'America/Argentina/Buenos_Aires') as day, COUNT(*) as n FROM donation_events GROUP BY day ORDER BY day DESC LIMIT 30")
            recientes   = await conn.fetch("SELECT event_type, country, currency, created_at FROM donation_events ORDER BY created_at DESC LIMIT 20")
        stats = {
            "total": total,
            "by_event": [dict(r) for r in by_event],
            "by_country": [dict(r) for r in by_country],
            "by_currency": [dict(r) for r in by_currency],
            "daily": [{"day": str(r["day"]), "n": r["n"]} for r in daily],
            "recientes": [{"event_type": r["event_type"], "country": r["country"] or "-", "currency": r["currency"] or "-", "created_at": r["created_at"].strftime("%d/%m %H:%M")} for r in recientes],
        }
    return templates.TemplateResponse(request, "admin.html", {
        "autenticado": True,
        "stats": stats,
    })
