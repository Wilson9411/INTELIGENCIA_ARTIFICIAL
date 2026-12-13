import os, sys
RAIZ = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, os.path.join(RAIZ, "ml"))
import pandas as pd
from generar_dataset import generar
import entrenar_modelo as em


def test_dataset_estructura_y_reproducible():
    a, b = generar(500), generar(500)
    assert a.equals(b)
    assert not a.isna().any().any()
    assert set(a["retraso"]) == {"bajo", "medio", "alto"}


def test_modelo_supera_linea_base():
    if not os.path.exists(em.CSV):
        generar().to_csv(em.CSV, index=False)
    r = em.entrenar()
    assert r["acc"] > r["acc_base"] + 0.2
    assert r["acc"] >= 0.85


def test_prediccion_sensata():
    em.entrenar()
    # hora pico + lluvia + evento en intermunicipal => no debe ser "bajo"
    assert em.predecir("intermunicipal", 50, 4, 18, 1, 1) != "bajo"
    # caminata sin lluvia ni evento => "bajo"
    assert em.predecir("caminata", 8, 2, 11, 0, 0) == "bajo"
