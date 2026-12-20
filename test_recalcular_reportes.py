"""tools/recalcular_reportes.py: reescribe solo el riesgo y deja el resto del Excel igual."""
import openpyxl
import pandas as pd

from analisis import MODULO_ARS
from tools import recalcular_reportes as rr


def _reporte(tmp_path):
    monto = f"${int(1_000 * MODULO_ARS * 0.95):,}".replace(",", ".")  # justo bajo el tope de 1.000 módulos
    flujo = pd.DataFrame([
        {"fecha": "2026-03-02", "organismo_contratante": "ORG", "tipo_proceso_bora": "Licitación Pública 1/26",
         "cuit_proveedor": "", "monto_adjudicado_bora": monto, "link_bora": "a", "etapa": "", "alerta": "",
         "indicadores_riesgo": "🟡 Adjudicación mismo día de publicación", "score_riesgo_licit": 1.3,
         "indice_riesgo_licit": 1.36, "nivel_riesgo_licit": "Bajo"},
        {"fecha": "2026-03-02", "organismo_contratante": "ORG", "tipo_proceso_bora": "Contratación Directa 2/26",
         "cuit_proveedor": None, "monto_adjudicado_bora": None, "link_bora": "b", "etapa": "", "alerta": "",
         "indicadores_riesgo": "🔴 Contratación Directa", "score_riesgo_licit": 3.0,
         "indice_riesgo_licit": 3.16, "nivel_riesgo_licit": "Medio"},
    ])
    rep = tmp_path / "reporte_2026-03-02.xlsx"
    flu = tmp_path / "flujo_licitaciones_2026-03-02.xlsx"
    with pd.ExcelWriter(rep) as w:
        flujo.to_excel(w, sheet_name="🚨 Flujo Completo", index=False)
        pd.DataFrame({"organismo": ["X"], "cantidad": [7]}).to_excel(w, sheet_name="📰 BORA Licitaciones", index=False)
        flujo.to_excel(w, sheet_name="⚠️ Riesgo Licitatorio", index=False)
    with pd.ExcelWriter(flu) as w:
        flujo.to_excel(w, sheet_name="🔗 Flujo Cruzado", index=False)
        flujo.iloc[[1]].to_excel(w, sheet_name="⚠️ Alertas Riesgo", index=False)
    return rep, flu


def test_reescribe_el_riesgo_y_nada_mas(tmp_path):
    rep, flu = _reporte(tmp_path)
    cambios = rr.recalcular_dia(str(rep), str(flu), aplicar=True)
    assert cambios["retirado_mismo_dia_sale"] == 1 and cambios["monto_limite_entra"] == 1

    wb = openpyxl.load_workbook(rep)
    assert wb.sheetnames == ["🚨 Flujo Completo", "📰 BORA Licitaciones", "⚠️ Riesgo Licitatorio"]
    f = pd.read_excel(rep, sheet_name="🚨 Flujo Completo", dtype=str).fillna("")
    assert "Monto Límite" in f.loc[0, "indicadores_riesgo"] and "publicación" not in f.loc[0, "indicadores_riesgo"]
    assert f.loc[1, "indicadores_riesgo"].startswith("🔴 Contratación Directa")
    assert list(f["link_bora"]) == ["a", "b"] and f.loc[1, "cuit_proveedor"] == ""  # vacío sigue vacío
    assert pd.read_excel(rep, sheet_name="📰 BORA Licitaciones")["cantidad"].tolist() == [7]
    riesgo = pd.read_excel(rep, sheet_name="⚠️ Riesgo Licitatorio")
    assert riesgo["indice_riesgo_licit"].is_monotonic_decreasing

    cruzado = pd.read_excel(flu, sheet_name="🔗 Flujo Cruzado", dtype=str)
    assert list(cruzado["indicadores_riesgo"]) == list(f["indicadores_riesgo"])
    alertas = pd.read_excel(flu, sheet_name="⚠️ Alertas Riesgo")
    # "Monto Límite" solo suma 2,5 (índice 2,6): la fila queda en Bajo y no entra en alertas
    assert f.loc[0, "nivel_riesgo_licit"] == "Bajo"
    assert list(alertas["link_bora"]) == ["b"] and set(alertas["nivel_riesgo_licit"]) == {"Medio"}


def test_sin_aplicar_no_escribe_y_es_idempotente(tmp_path):
    rep, flu = _reporte(tmp_path)
    antes = rep.read_bytes()
    rr.recalcular_dia(str(rep), str(flu), aplicar=False)
    assert rep.read_bytes() == antes
    rr.recalcular_dia(str(rep), str(flu), aplicar=True)
    segunda = rr.recalcular_dia(str(rep), str(flu), aplicar=False)
    assert segunda["indicadores_riesgo"] == 0 and segunda["nivel_riesgo_licit"] == 0
