import pandas as pd
import pytest

from extensiones import red_rubros as rr


def _avisos(filas):
    return pd.DataFrame(filas, columns=["aviso_id", "organismo", "categoria", "fecha_publicacion"])


def _muchos(org, cat, n, desde=0, fecha="2026-03-02"):
    return [(str(desde + i) + org[:2], org, cat, fecha) for i in range(n)]


def test_familia():
    assert rr.familia("SERVICIOS - LIMPIEZA") == "SERVICIOS"
    assert rr.familia("VARIOS - VARIOS") == "VARIOS"


def test_descarta_dictamenes_y_ventas_y_repetidos():
    filas = (_muchos("A", "SERVICIOS - LIMPIEZA", 25)
             + _muchos("A", "DICTAMEN DE EVALUACION - DICTAMEN DE EVALUACION", 5, 100)
             + _muchos("A", "VENTAS Y OFRECIMIENTOS DEL ESTADO - VARIOS", 4, 200)
             + _muchos("A", "SERVICIOS - LIMPIEZA", 25))  # mismos aviso_id: no se cuentan dos veces
    r = rr.armar_red(_avisos(filas))
    assert r["resumen"]["avisos"] == 25
    assert r["resumen"]["descartados_no_compras"] == 9
    assert r["resumen"]["avisos_leidos"] == 34


def test_organismos_chicos_cuentan_pero_no_se_dibujan():
    filas = _muchos("GRANDE", "SERVICIOS - LIMPIEZA", 30) + _muchos("CHICO", "OBRAS - CIVILES", 5, 500)
    r = rr.armar_red(_avisos(filas))
    assert r["resumen"]["organismos"] == 2 and r["resumen"]["organismos_en_el_dibujo"] == 1
    assert [n["label"] for n in r["nodos"] if n["tipo"] == "organismo"] == ["GRANDE"]
    assert r["resumen"]["avisos"] == 35


def test_aristas_y_concentracion():
    filas = (_muchos("A", "SERVICIOS - LIMPIEZA", 18) + _muchos("A", "OBRAS - CIVILES", 6, 100)
             + _muchos("A", "SUMINISTROS - EFECTOS VARIOS", 1, 200))
    r = rr.armar_red(_avisos(filas))
    org = next(n for n in r["nodos"] if n["tipo"] == "organismo")
    assert org["avisos"] == 25 and org["rubro_principal"] == "SERVICIOS - LIMPIEZA" and org["pct_rubro_principal"] == 72.0
    assert sorted(a["avisos"] for a in r["aristas"]) == [6, 18]  # el rubro con 1 solo aviso queda fuera del dibujo
    assert {n["familia"] for n in r["nodos"] if n["tipo"] == "rubro"} == {"SERVICIOS", "OBRAS"}


def test_sin_datos_devuelve_red_vacia():
    r = rr.armar_red(_avisos([]))
    assert r["nodos"] == [] and r["aristas"] == [] and r["resumen"]["desde"] is None


def test_no_hay_nombres_de_personas():
    claves = set(rr.armar_red(_avisos(_muchos("A", "SERVICIOS - LIMPIEZA", 25)))["nodos"][0])
    assert not claves & {"cuit", "proveedor", "adjudicatario", "nombre"}


def test_leer_avisos_saltea_reportes_sin_la_hoja(tmp_path):
    carpeta = tmp_path / "2026-03"
    carpeta.mkdir()
    with pd.ExcelWriter(carpeta / "reporte_2026-03-02.xlsx") as w:
        _avisos([("1", "A", "SERVICIOS - LIMPIEZA", "2026-03-02")]).to_excel(w, sheet_name=rr.HOJA, index=False)
    with pd.ExcelWriter(carpeta / "reporte_2026-03-03.xlsx") as w:
        pd.DataFrame({"x": [1]}).to_excel(w, sheet_name="otra", index=False)
    assert len(rr.leer_avisos(str(tmp_path))) == 1
    assert rr.firma(str(tmp_path)) == (2, "reporte_2026-03-03.xlsx")


def test_endpoint_arma_la_red_y_la_pagina_responde(tmp_path, monkeypatch):
    pytest.importorskip("httpx")
    pytest.importorskip("asyncpg")
    from fastapi.testclient import TestClient
    import main
    carpeta = tmp_path / "2026-03"
    carpeta.mkdir()
    with pd.ExcelWriter(carpeta / "reporte_2026-03-02.xlsx") as w:
        _avisos(_muchos("A", "SERVICIOS - LIMPIEZA", 25)).to_excel(w, sheet_name=rr.HOJA, index=False)
    monkeypatch.setattr(main, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(main, "_red_cache", None)
    c = TestClient(main.app)
    r = c.get("/api/red-rubros")
    assert r.status_code == 200 and r.json()["resumen"]["avisos"] == 25
    assert c.get("/red").status_code == 200
    monkeypatch.setattr(main, "DATA_DIR", str(tmp_path / "vacio"))
    assert c.get("/api/red-rubros").status_code == 404
