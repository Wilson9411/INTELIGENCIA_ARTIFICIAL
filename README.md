# Sistema inteligente basado en reglas: ruta Funza → Estadio El Campín

Sistema en Python con una base de conocimiento escrita como hechos y reglas
lógicas (estilo Prolog), un motor de inferencia con encadenamiento hacia atrás
(cap. 2 y 3 del libro) y búsqueda heurística A* (cap. 9) para hallar la mejor
ruta en el transporte masivo (TransMilenio) de Bogotá.

## Estructura
- `motor_logico.py`: unificación y encadenamiento hacia atrás.
- `base_conocimiento.py`: hechos (`tramo`, `heuristica`...) y reglas (`arco`, `conectado`).
- `planificador.py`: A* que consulta la base de conocimiento.
- `main.py`: ejecución por consola.
- `tests/test_ruta.py`: pruebas.

## Ejecución
Requiere Python 3.9+.
```bash
python main.py                              # funza -> estadio_campin
python main.py portal_americas estadio_campin
pip install pytest && python -m pytest -v   # pruebas
```

## Componente de aprendizaje supervisado (árbol de decisión)
```bash
pip install scikit-learn pandas matplotlib joblib pytest
python ml/generar_dataset.py     # crea data/viajes_transporte.csv (sintético)
python ml/entrenar_modelo.py     # entrena, evalúa y guarda resultados/
python -m pytest -v              # 7 pruebas
```
Documentos: `docs/descripcion_datos.md`, `docs/pruebas_ml.md`.
El modelo predice el nivel de retraso (bajo/medio/alto) de cada tramo.

## Componente de aprendizaje no supervisado (agrupamiento)
```bash
python ml/generar_dataset_demanda.py   # data/demanda_estaciones.csv (sintético)
python ml/agrupar_estaciones.py        # K-means + jerárquico, resultados_no_supervisado/
python -m pytest -v                    # 10 pruebas en total
```
Documentos: `docs/descripcion_datos_no_supervisado.md`, `docs/pruebas_no_supervisado.md`.
Agrupa estación/hora en perfiles de demanda: valle, pico y saturación/evento.

## Nota
Los tiempos son estimaciones académicas; verificar con TransMiApp.

## Autor
- Tu nombre (usuario GitHub)
