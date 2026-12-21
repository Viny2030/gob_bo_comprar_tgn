"""Grafo de información de Comprar: organismo <-> rubro de los avisos de licitación del BORA.

Cuenta avisos publicados (una convocatoria, un aviso), no montos ni contratos adjudicados:
un aviso dice que el organismo salió a comprar algo de ese rubro, no cuánto gastó.
Se descartan las categorías que no son compras (dictámenes de evaluación y ventas del Estado).
Solo cifras agregadas: no hay nombres de personas ni de proveedores.
"""
import glob
import os

import pandas as pd

HOJA = "📰 BORA Licitaciones"
NO_SON_COMPRAS = ("DICTAMEN", "VENTAS Y OFRECIMIENTOS")
MIN_AVISOS_ORGANISMO = 20  # los organismos con menos avisos entran al resumen, no al dibujo
MIN_AVISOS_ARISTA = 2


def familia(categoria: str) -> str:
    """'SERVICIOS - LIMPIEZA' -> 'SERVICIOS'."""
    return str(categoria).split(" - ")[0].strip()


def leer_avisos(data_dir: str) -> pd.DataFrame:
    """Todos los avisos de licitación guardados en los reportes diarios, sin repetir aviso_id."""
    partes = []
    for ruta in sorted(glob.glob(os.path.join(data_dir, "*", "reporte_202*.xlsx"))):
        try:
            partes.append(pd.read_excel(ruta, sheet_name=HOJA, dtype=str))
        except Exception:  # reporte sin esa hoja (anterior a su creación) o dañado: se saltea
            continue
    if not partes:
        return pd.DataFrame(columns=["aviso_id", "organismo", "categoria", "fecha_publicacion"])
    return pd.concat(partes, ignore_index=True)


def armar_red(avisos: pd.DataFrame) -> dict:
    d = avisos.dropna(subset=["aviso_id", "organismo", "categoria"]).drop_duplicates("aviso_id").copy()
    total = len(d)
    d["categoria"] = d["categoria"].str.strip()
    d["organismo"] = d["organismo"].str.strip()
    fuera = d["categoria"].str.upper().str.startswith(NO_SON_COMPRAS)
    d = d[~fuera]
    por_org = d["organismo"].value_counts()
    grandes = por_org[por_org >= MIN_AVISOS_ORGANISMO].index
    g = d[d["organismo"].isin(grandes)]
    pares = g.groupby(["organismo", "categoria"]).size()
    pares = pares[pares >= MIN_AVISOS_ARISTA]
    orgs = sorted({o for o, _ in pares.index})
    rubros = sorted({c for _, c in pares.index})
    ids_o = {o: f"o{i}" for i, o in enumerate(orgs)}
    ids_r = {c: f"r{i}" for i, c in enumerate(rubros)}
    nodos = []
    for o in orgs:
        propios = g[g["organismo"] == o]["categoria"].value_counts()
        principal = propios.index[0]
        nodos.append({"id": ids_o[o], "tipo": "organismo", "label": o, "avisos": int(por_org[o]),
                      "rubros": int(len(propios)), "rubro_principal": principal,
                      "pct_rubro_principal": round(100 * propios.iloc[0] / por_org[o], 1)})
    por_rubro = g["categoria"].value_counts()
    for c in rubros:
        nodos.append({"id": ids_r[c], "tipo": "rubro", "label": c, "familia": familia(c), "avisos": int(por_rubro[c]),
                      "organismos": int(g[g["categoria"] == c]["organismo"].nunique())})
    aristas = [{"from": ids_o[o], "to": ids_r[c], "avisos": int(n)} for (o, c), n in pares.items()]
    fechas = pd.to_datetime(d["fecha_publicacion"], errors="coerce").dropna()
    return {"nodos": nodos, "aristas": aristas,
            "resumen": {"avisos": int(len(d)), "avisos_leidos": total, "descartados_no_compras": int(fuera.sum()),
                        "organismos": int(len(por_org)), "organismos_en_el_dibujo": len(orgs),
                        "avisos_en_el_dibujo": int(len(g)), "rubros": int(d["categoria"].nunique()),
                        "min_avisos_organismo": MIN_AVISOS_ORGANISMO, "min_avisos_arista": MIN_AVISOS_ARISTA,
                        "desde": str(fechas.min().date()) if len(fechas) else None,
                        "hasta": str(fechas.max().date()) if len(fechas) else None,
                        "fuente": "Boletín Oficial, sección tercera"}}


def generar(data_dir: str) -> dict:
    return armar_red(leer_avisos(data_dir))


def firma(data_dir: str) -> tuple:
    """Cambia cuando aparece un reporte nuevo: sirve para saber si el cache sigue vigente."""
    archivos = sorted(glob.glob(os.path.join(data_dir, "*", "reporte_202*.xlsx")))
    return (len(archivos), os.path.basename(archivos[-1]) if archivos else "")
