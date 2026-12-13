"""Genera un dataset SINTÉTICO (simulado) de viajes por los tramos de la ruta
Funza -> Estadio El Campín. Se usa porque no se dispone de registros reales
etiquetados por tramo; la lógica de simulación está documentada en
docs/descripcion_datos.md. Semilla fija => reproducible."""
import os
import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (tramo, tipo, minutos_base) -> mismos tiempos de la base de conocimiento
TRAMOS = [
    ("funza_portal_80", "intermunicipal", 50),
    ("portal_80_av_cali", "troncal", 6),
    ("av_cali_boyaca", "troncal", 4),
    ("boyaca_av_68", "troncal", 4),
    ("av_68_movistar_arena", "troncal", 8),
    ("funza_portal_americas", "intermunicipal", 65),
    ("portal_americas_marsella", "troncal", 4),
    ("marsella_bandera", "troncal", 5),
    ("bandera_campin_uan", "troncal", 22),
    ("movistar_arena_estadio", "caminata", 8),
    ("campin_uan_estadio", "caminata", 6),
]


def generar(n=3000, semilla=42):
    rng = np.random.default_rng(semilla)
    filas = []
    for _ in range(n):
        tramo, tipo, base = TRAMOS[rng.integers(len(TRAMOS))]
        dia = int(rng.integers(0, 7))          # 0=lunes ... 6=domingo
        hora = int(rng.integers(5, 23))
        lluvia = int(rng.random() < 0.25)
        evento = int(rng.random() < 0.10 and dia in (4, 5, 6))
        pico = (6 <= hora <= 9 or 16 <= hora <= 19) and dia < 5

        factor = 1.0
        if tipo == "intermunicipal":
            factor += 0.45 * pico + 0.20 * lluvia + 0.15 * evento
        elif tipo == "troncal":
            factor += 0.35 * pico + 0.08 * lluvia + 0.30 * evento
        else:  # caminata
            factor += 0.30 * lluvia + 0.15 * evento
        factor += rng.normal(0, 0.06)
        real = round(base * max(factor, 0.9), 1)
        ratio = real / base
        if ratio < 1.15:
            etiqueta = "bajo"
        elif ratio < 1.40:
            etiqueta = "medio"
        else:
            etiqueta = "alto"
        filas.append((tramo, tipo, base, dia, hora, lluvia, evento, real,
                      etiqueta))
    return pd.DataFrame(filas, columns=[
        "tramo", "tipo_tramo", "minutos_base", "dia_semana", "hora",
        "lluvia", "evento_campin", "minutos_reales", "retraso"])


if __name__ == "__main__":
    df = generar()
    ruta = os.path.join(RAIZ, "data", "viajes_transporte.csv")
    df.to_csv(ruta, index=False)
    print(f"Dataset guardado en {ruta}: {df.shape[0]} filas, {df.shape[1]} columnas")
    print(df["retraso"].value_counts())
