import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from planificador import mejor_ruta
from base_conocimiento import construir_kb


def test_ruta_principal_por_portal_80():
    g, camino = mejor_ruta("funza", "estadio_campin")
    nodos = [n for n, _, _ in camino]
    assert nodos[0] == "funza" and nodos[-1] == "estadio_campin"
    assert "portal_80" in nodos and "movistar_arena" in nodos
    assert g == 85


def test_regla_bidireccional():
    kb = construir_kb()
    assert kb.todas(("conectado", "estadio_campin", "campin_uan"), "X")


def test_ruta_inexistente():
    g, camino = mejor_ruta("estadio_campin", "isla_inexistente")
    assert g is None


def test_origen_igual_destino():
    g, _ = mejor_ruta("portal_80", "portal_80")
    assert g == 0
