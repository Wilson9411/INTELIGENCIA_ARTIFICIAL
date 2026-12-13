# Descripción de los datos - Aprendizaje no supervisado

## 1. Fuente
No se dispone de registros reales de demanda por estación y hora para la ruta
Funza - Estadio El Campín, por lo que se **desarrolló un dataset sintético**
(`ml/generar_dataset_demanda.py`, semilla 42). Se simulan tres regímenes de
operación (valle, pico, evento) con medias y desviaciones distintas; la columna
`regimen_simulado` **no se usa para entrenar**, solo para validar el
agrupamiento al final. Fuentes reales que podrían sustituirlo: datos abiertos
de TransMilenio / Datos Abiertos Bogotá (validaciones por estación y hora).

**Sobremuestreo deliberado:** el 15 % de las filas se generan en ventanas de
evento (Movistar Arena y Campín-UAN, viernes a domingo, 17-22 h). Sin él, los
eventos serían menos del 2 % y ningún criterio los detectaría como grupo.

## 2. Archivo
`data/demanda_estaciones.csv` - 2400 filas, 8 columnas, sin nulos.

| Columna | Descripción |
|---|---|
| estacion | 9 estaciones de la red modelada |
| dia_semana | 0 = lunes ... 6 = domingo |
| hora | 5 a 22 |
| pasajeros_hora | Pasajeros por hora (simulado) |
| ocupacion_pct | Ocupación de los buses (%), puede superar 100 en saturación |
| espera_min | Tiempo de espera medio (min) |
| velocidad_kmh | Velocidad media del servicio (km/h) |
| regimen_simulado | valle / pico / evento (solo validación, no entra al modelo) |

Composición: valle 1352, pico 691, evento 357.

## 3. Variables del modelo
Se agrupa con pasajeros_hora, ocupacion_pct, espera_min y velocidad_kmh,
estandarizadas (media 0, desviación 1) porque K-means usa distancias.
