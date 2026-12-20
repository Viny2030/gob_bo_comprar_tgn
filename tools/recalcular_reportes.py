"""
tools/recalcular_reportes.py
============================
Vuelve a aplicar la Matriz de Riesgo Licitatorio vigente (analisis.py) a los
reportes guardados en data/ y los REESCRIBE en su lugar. A diferencia de
tools/recalcular_historico.py, que deja copias en otra carpeta, este cambia lo
que muestra el sitio.

Solo toca el riesgo: las columnas indicadores_riesgo, score_riesgo_licit,
indice_riesgo_licit y nivel_riesgo_licit de las hojas de flujo, y las hojas que
se arman a partir de ellas ("⚠️ Riesgo Licitatorio" y "⚠️ Alertas Riesgo"). El
resto de cada Excel (otras hojas, otras columnas, tipos de celda) queda igual.

Motivo (2026-12-20): los reportes de 2026 se calcularon con un módulo de
$50.000, cuando el vigente es $40.000 (Dec. 666/2024), y los anteriores a
octubre conservan el indicador retirado "Adjudicación mismo día de
publicación". Los originales quedan en el historial de git.

Uso:
    python tools/recalcular_reportes.py              # muestra qué cambiaría
    python tools/recalcular_reportes.py --aplicar    # reescribe los Excel
    python tools/recalcular_reportes.py --desde 2026-09-01 --aplicar
"""
import argparse
import collections
import contextlib
import glob
import io
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402

from analisis import analizar_adjudicaciones  # noqa: E402

RIESGO = ["indicadores_riesgo", "score_riesgo_licit", "indice_riesgo_licit", "nivel_riesgo_licit"]
COLS_RIESGO_LICITATORIO = ["fecha", "organismo_contratante", "tipo_proceso_bora", "cuit_proveedor",
                           "monto_adjudicado_bora", "indicadores_riesgo", "score_riesgo_licit",
                           "indice_riesgo_licit", "nivel_riesgo_licit", "etapa", "alerta", "link_bora"]
_NUMERICAS = {"score_riesgo_licit", "indice_riesgo_licit"}


def _tabla(ws) -> tuple:
    """(encabezado, filas con los valores tal como están en la celda)."""
    filas = list(ws.iter_rows(values_only=True))
    if not filas:
        return [], []
    return list(filas[0]), [list(f) for f in filas[1:]]


def _como_texto(encabezado, filas) -> pd.DataFrame:
    """Para calcular: celdas vacías como "" (no como "None", que contaría como CUIT)."""
    return pd.DataFrame([["" if v is None else str(v) for v in f] for f in filas], columns=encabezado)


def _valor(columna, v):
    if columna in _NUMERICAS:
        n = pd.to_numeric(v, errors="coerce")
        return None if pd.isna(n) else float(n)
    return None if v is None or (isinstance(v, float) and pd.isna(v)) else v


def riesgo_vigente(encabezado, filas, df_tgn) -> pd.DataFrame:
    """Columnas de riesgo recalculadas, una fila por fila de entrada."""
    df = _como_texto(encabezado, filas).drop(columns=[c for c in RIESGO if c in encabezado])
    with contextlib.redirect_stdout(io.StringIO()):  # analizar_adjudicaciones imprime un resumen
        nuevo = analizar_adjudicaciones(df, df_tgn)
    return nuevo[RIESGO].reset_index(drop=True)


def _escribir_columnas(ws, encabezado, nuevo: pd.DataFrame) -> None:
    for col in RIESGO:
        if col not in encabezado:
            encabezado.append(col)
            ws.cell(row=1, column=len(encabezado), value=col)
        j = encabezado.index(col) + 1
        for i, v in enumerate(nuevo[col], start=2):
            ws.cell(row=i, column=j, value=_valor(col, v))


def _reemplazar_hoja(wb, nombre, encabezado, filas) -> None:
    """Reescribe la hoja con el mismo nombre y posición."""
    pos = wb.sheetnames.index(nombre) if nombre in wb.sheetnames else len(wb.sheetnames)
    if nombre in wb.sheetnames:
        del wb[nombre]
    if not filas:
        return
    ws = wb.create_sheet(nombre, pos)
    ws.append(encabezado)
    for f in filas:
        ws.append([_valor(c, v) for c, v in zip(encabezado, f)])


def _con_riesgo(encabezado, filas, nuevo):
    """Las filas con los valores de riesgo nuevos (encabezado con las 4 columnas)."""
    enc = list(encabezado) + [c for c in RIESGO if c not in encabezado]
    salida = []
    for f, (_, r) in zip(filas, nuevo.iterrows()):
        fila = dict(zip(encabezado, f))
        fila.update(r.to_dict())
        salida.append([fila.get(c) for c in enc])
    return enc, salida


def recalcular_dia(reporte: str, flujo: str, aplicar: bool) -> dict:
    """Cuenta (y si aplicar, escribe) los cambios de un día."""
    cambios = collections.Counter()
    wb1 = openpyxl.load_workbook(reporte)
    if "🚨 Flujo Completo" not in wb1.sheetnames:
        return cambios
    enc, filas = _tabla(wb1["🚨 Flujo Completo"])
    if not filas or "organismo_contratante" not in enc:
        return cambios
    df_tgn = _como_texto(*_tabla(wb1["💰 TGN"])) if "💰 TGN" in wb1.sheetnames else None
    nuevo = riesgo_vigente(enc, filas, df_tgn)
    viejo = _como_texto(enc, filas)
    for c in ("indicadores_riesgo", "nivel_riesgo_licit"):
        if c in viejo.columns:
            cambios[c] += int((viejo[c].astype(str) != nuevo[c].astype(str)).sum())
    cambios["filas"] += len(filas)
    for patron, nombre in (("Monto Límite", "monto_limite"), ("de publicación", "retirado_mismo_dia")):
        antes = viejo.get("indicadores_riesgo", pd.Series(dtype=str)).astype(str).str.contains(patron)
        despues = nuevo["indicadores_riesgo"].astype(str).str.contains(patron)
        cambios[f"{nombre}_sale"] += int((antes & ~despues).sum())
        cambios[f"{nombre}_entra"] += int((~antes & despues).sum())
    if not aplicar:
        return cambios

    enc_r, filas_r = _con_riesgo(enc, filas, nuevo)
    _escribir_columnas(wb1["🚨 Flujo Completo"], list(enc), nuevo)
    tabla = pd.DataFrame(filas_r, columns=enc_r)
    if "⚠️ Riesgo Licitatorio" in wb1.sheetnames:
        cols = [c for c in COLS_RIESGO_LICITATORIO if c in tabla.columns]
        orden = tabla.assign(_i=pd.to_numeric(tabla["indice_riesgo_licit"], errors="coerce"))
        orden = orden.sort_values("_i", ascending=False, kind="stable")[cols]
        _reemplazar_hoja(wb1, "⚠️ Riesgo Licitatorio", cols, orden.values.tolist())
    wb1.save(reporte)

    if os.path.exists(flujo):
        wb2 = openpyxl.load_workbook(flujo)
        if "🔗 Flujo Cruzado" in wb2.sheetnames:
            enc2, filas2 = _tabla(wb2["🔗 Flujo Cruzado"])
            mismo = (len(filas2) == len(filas) and "link_bora" in enc2 and "link_bora" in enc
                     and [f[enc2.index("link_bora")] for f in filas2] == [f[enc.index("link_bora")] for f in filas])
            nuevo2 = nuevo if mismo else riesgo_vigente(enc2, filas2, df_tgn)
            _escribir_columnas(wb2["🔗 Flujo Cruzado"], list(enc2), nuevo2)
            enc2r, filas2r = _con_riesgo(enc2, filas2, nuevo2)
            t2 = pd.DataFrame(filas2r, columns=enc2r)
            if "💰 Cobraron en TGN" in wb2.sheetnames and "cobro_en_tgn" in t2.columns:
                _reemplazar_hoja(wb2, "💰 Cobraron en TGN", enc2r,
                                 t2[t2["cobro_en_tgn"] == "✅ SÍ"].values.tolist())
            alto = t2[t2["nivel_riesgo_licit"].isin(["Alto", "Medio"])].assign(
                _i=lambda d: pd.to_numeric(d["indice_riesgo_licit"], errors="coerce"))
            alto = alto.sort_values("_i", ascending=False, kind="stable").drop(columns="_i")
            _reemplazar_hoja(wb2, "⚠️ Alertas Riesgo", enc2r, alto.values.tolist())
        wb2.save(flujo)
    return cambios


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--data-dir", default=os.path.join(RAIZ, "data"))
    p.add_argument("--desde", default="")
    p.add_argument("--aplicar", action="store_true", help="reescribir los Excel (si no, solo informa)")
    a = p.parse_args(argv)
    total, dias = collections.Counter(), 0
    for reporte in sorted(glob.glob(os.path.join(a.data_dir, "*", "reporte_*.xlsx"))):
        fecha = re.search(r"(\d{4}-\d{2}-\d{2})", os.path.basename(reporte)).group(1)
        if fecha < a.desde:
            continue
        flujo = os.path.join(os.path.dirname(reporte), f"flujo_licitaciones_{fecha}.xlsx")
        c = recalcular_dia(reporte, flujo, a.aplicar)
        dias += bool(c.get("filas"))
        total.update(c)
    print(f"{'Reescritos' if a.aplicar else 'Cambiarían'}: {dias} días, {total['filas']} filas")
    for k in ("indicadores_riesgo", "nivel_riesgo_licit", "monto_limite_sale", "monto_limite_entra",
              "retirado_mismo_dia_sale", "retirado_mismo_dia_entra"):
        print(f"  {k}: {total[k]}")
    return total


if __name__ == "__main__":
    main()
