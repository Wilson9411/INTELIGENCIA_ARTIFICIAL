"""Dataset SINTÉTICO de demanda por estación y hora (sin etiquetas) para
agrupamiento. Se simulan 3 regímenes de operación (valle, pico y evento) pero
la columna `regimen_simulado` NO se usa para entrenar: solo sirve para
validar el agrupamiento al final. Semilla fija => reproducible."""
import os
import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESTACIONES = ["portal_80", "av_cali", "boyaca", "av_68", "movistar_arena",
              "portal_americas", "marsella", "bandera", "campin_uan"]
PERFILES = {  # media de (pasajeros_hora, ocupacion_pct, espera_min, velocidad_kmh)
    "valle":  (350, 35, 3.5, 24),
    "pico":   (1900, 92, 7.5, 14),
    "evento": (2800, 112, 12.0, 9),
}
DESV = (120, 6, 1.0, 2.0)


def generar(n=2400, semilla=42):
    rng = np.random.default_rng(semilla)
    filas = []
    for _ in range(n):
        if rng.random() < 0.15:
            # muestreo dirigido a jornadas de evento en El Campín (sobremuestreo
            # deliberado: de lo contrario los eventos serían <2 % de los datos)
            est = ("movistar_arena", "campin_uan")[rng.integers(2)]
            dia = int(rng.integers(4, 7))
            hora = int(rng.integers(17, 23))
        else:
            est = ESTACIONES[rng.integers(len(ESTACIONES))]
            dia = int(rng.integers(0, 7))
            hora = int(rng.integers(5, 23))
        if est in ("movistar_arena", "campin_uan") and dia in (4, 5, 6) \
                and 17 <= hora <= 22 and rng.random() < 0.8:
            reg = "evento"
        elif dia < 5 and (6 <= hora <= 9 or 16 <= hora <= 19):
            reg = "pico"
        else:
            reg = "valle"
        m = PERFILES[reg]
        pas, ocu, esp, vel = (max(rng.normal(m[i], DESV[i]), 1) for i in range(4))
        filas.append((est, dia, hora, round(pas), round(ocu, 1),
                      round(esp, 1), round(vel, 1), reg))
    return pd.DataFrame(filas, columns=[
        "estacion", "dia_semana", "hora", "pasajeros_hora", "ocupacion_pct",
        "espera_min", "velocidad_kmh", "regimen_simulado"])


if __name__ == "__main__":
    df = generar()
    ruta = os.path.join(RAIZ, "data", "demanda_estaciones.csv")
    df.to_csv(ruta, index=False)
    print(f"Guardado {ruta}: {df.shape}")
    print(df["regimen_simulado"].value_counts())
