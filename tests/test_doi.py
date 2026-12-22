"""El DOI citado del artículo es el que existe: Journal of Financial Crime 28(2), pp. 580-592."""
from pathlib import Path

PAGINA = Path(__file__).parent.parent / "templates/documentacion.html"


def test_doi_del_articulo():
    texto = PAGINA.read_text(encoding="utf-8")
    assert "JFC-03-2020-0054" not in texto and "10.1108/JFC-07-2019-0104" in texto
