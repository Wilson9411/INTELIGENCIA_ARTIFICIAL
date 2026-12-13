import os, sys
RAIZ = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, os.path.join(RAIZ, "ml"))
from generar_dataset_demanda import generar
import agrupar_estaciones as ag


def _asegurar_csv():
    if not os.path.exists(ag.CSV):
        generar().to_csv(ag.CSV, index=False)


def test_dataset_reproducible_y_sin_nulos():
    a, b = generar(300), generar(300)
    assert a.equals(b) and not a.isna().any().any()
    assert set(a["regimen_simulado"]) == {"valle", "pico", "evento"}


def test_k_optimo_y_calidad():
    _asegurar_csv()
    res, _ = ag.ejecutar()
    assert res["k_opt"] == 3
    assert res["silueta"] > 0.6
    assert res["k_silueta"] in (2, 3)
    assert res["davies_bouldin"] < 1.0


def test_recupera_regimenes_y_coincide_jerarquico():
    _asegurar_csv()
    res, centros = ag.ejecutar()
    assert res["ari_kmeans"] > 0.85
    assert res["ari_kmeans_vs_jer"] > 0.85
    assert set(centros["interpretacion"]) == {"valle", "pico", "saturación/evento"}
