# Descripción de los datos

## 1. Fuente
No se contó con registros reales etiquetados por tramo para la ruta
Funza → Estadio El Campín, por lo que se **desarrolló un dataset sintético**
(simulado) con una muestra de viajes (`ml/generar_dataset.py`, semilla 42,
reproducible). Los tramos, tipos y tiempos base son los de la base de
conocimiento de la actividad anterior. Las variables y sus efectos (hora pico,
lluvia, eventos en el estadio) siguen reglas plausibles definidas por el equipo,
más ruido aleatorio normal (σ = 0,06). **Los resultados del modelo son por
tanto demostrativos y no reflejan mediciones reales.**
Fuentes reales que podrían sustituirlo en un trabajo futuro: datos abiertos de
TransMilenio / Datos Abiertos Bogotá (validaciones y tiempos de viaje) y
registros de lluvia del IDEAM.

## 2. Archivo
`data/viajes_transporte.csv` — 3000 filas, 9 columnas, sin valores nulos.

| Columna | Tipo | Descripción |
|---|---|---|
| tramo | texto | Tramo recorrido (11 tramos de la red) |
| tipo_tramo | categórica | intermunicipal, troncal o caminata |
| minutos_base | numérica | Tiempo nominal del tramo (min) |
| dia_semana | entera 0–6 | 0 = lunes … 6 = domingo |
| hora | entera 5–22 | Hora de inicio del tramo |
| lluvia | binaria | 1 si llovía |
| evento_campin | binaria | 1 si había evento en El Campín (solo vie–dom) |
| minutos_reales | numérica | Tiempo observado (simulado) |
| **retraso** | **objetivo** | bajo (<15 % sobre base), medio (15–40 %), alto (≥40 %) |

## 3. Distribución de la variable objetivo
bajo 1854 (61,8 %) · medio 726 (24,2 %) · alto 420 (14,0 %).
Está desbalanceada, por lo que se usó partición estratificada y se reporta
precisión/recall por clase.

## 4. Variables usadas por el modelo
tipo_tramo (one-hot), minutos_base, dia_semana, hora, lluvia, evento_campin.
Se excluyen `tramo` (redundante con tipo y tiempo base) y `minutos_reales`
(fuga de información: la etiqueta se calcula a partir de ella).
