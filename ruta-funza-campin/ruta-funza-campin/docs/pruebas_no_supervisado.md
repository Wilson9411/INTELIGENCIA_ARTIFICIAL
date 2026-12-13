# Pruebas realizadas - Aprendizaje no supervisado

## 1. Pruebas automáticas (`python -m pytest -v`)
Resultado: **10 passed** en total; 3 son de este componente (`tests/test_clustering.py`):
- Dataset reproducible, sin nulos y con los tres regímenes.
- Calidad: silueta > 0,6 y Davies-Bouldin < 1,0 con k = 3.
- El agrupamiento recupera los regímenes simulados (ARI > 0,85) y K-means coincide con el jerárquico (ARI > 0,85); los centroides se interpretan como valle, pico y saturación/evento.

## 2. Resultados (`python ml/agrupar_estaciones.py`)
```
k con mayor silueta: 2; k elegido: 3 (diferencia de silueta < 0,05 e interpretabilidad)
Silueta por k: {2: np.float64(0.752), 3: np.float64(0.744), 4: np.float64(0.436), 5: np.float64(0.432), 6: np.float64(0.304), 7: np.float64(0.287), 8: np.float64(0.29)}
Silueta K-means: 0.744
Índice Davies-Bouldin (menor es mejor): 0.403
ARI K-means vs régimen simulado: 1.000
ARI jerárquico vs régimen simulado: 1.000
ARI K-means vs jerárquico: 1.000

Centroides (en unidades originales):
         pasajeros_hora  ocupacion_pct  espera_min  velocidad_kmh  tamaño     interpretacion
cluster                                                                                     
0                2800.0          111.9        12.0            9.0     357  saturación/evento
1                 348.0           34.9         3.5           23.9    1352              valle
2                1902.0           91.7         7.5           14.1     691               pico

Perfil vs régimen simulado (validación externa):
regimen_simulado   evento  pico  valle
perfil                                
pico                    0   691      0
saturación/evento     357     0      0
valle                   0     0   1352

Proporción de cada perfil por estación:
perfil           pico  saturación/evento  valle
estacion                                       
av_68            0.35               0.00   0.65
av_cali          0.34               0.00   0.66
bandera          0.37               0.00   0.63
boyaca           0.29               0.00   0.71
campin_uan       0.19               0.42   0.39
marsella         0.33               0.00   0.67
movistar_arena   0.22               0.44   0.34
portal_80        0.36               0.00   0.64
portal_americas  0.29               0.00   0.71

```

## 3. Análisis
- **Elección de k:** la silueta es casi igual para k=2 (0,752) y k=3 (0,744). Se eligió k=3 porque la diferencia es menor a 0,05, el codo cambia de pendiente en k=3 y k=3 separa "evento" de "pico", distinción útil para el proyecto. Es una decisión de criterio, declarada en el código.
- **Interpretación:** valle (348 pasajeros/h, 35 % ocupación, 3,5 min espera), pico (1902, 92 %, 7,5 min) y saturación/evento (2800, 112 %, 12 min, 9 km/h).
- **Hallazgo:** los grupos de saturación aparecen casi solo en Movistar Arena (44 %) y Campín-UAN (42 %); en las demás estaciones son 0 %. Es coherente con cómo se simuló, no un descubrimiento sobre la realidad.
- **Validación:** ARI = 1,0 contra el régimen simulado y entre algoritmos. Es un valor ideal porque los grupos sintéticos están muy separados; con datos reales sería menor.
- **Limitación:** los datos son sintéticos y los grupos reflejan las reglas con que se generaron.

## 4. Evidencia
`resultados_no_supervisado/`: metricas_agrupamiento.txt, codo_silueta.png, clusters_pca.png, demanda_con_clusters.csv.
