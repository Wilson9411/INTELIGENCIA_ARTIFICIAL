# Pruebas realizadas al componente de aprendizaje automático

## 1. Pruebas automáticas (`python -m pytest -v`)
Resultado: **7 passed** (4 del planificador por reglas y 3 del modelo).
- `test_dataset_estructura_y_reproducible`: mismo dataset con misma semilla, sin nulos, tres clases.
- `test_modelo_supera_linea_base`: exactitud ≥ 0,85 y al menos 0,20 por encima de la línea base.
- `test_prediccion_sensata`: hora pico + lluvia + evento en tramo intermunicipal no es "bajo"; caminata sin lluvia ni evento es "bajo".

## 2. Validación del modelo (`python ml/entrenar_modelo.py`)
Partición 80/20 estratificada (semilla 42), búsqueda de hiperparámetros con validación cruzada de 5 pliegues.

```
Filas train/test: 2400/600
Exactitud línea base (clase mayoritaria): 0.618
Exactitud árbol sin poda: 0.842 (profundidad 18)
Mejores hiperparámetros (CV=5): {'criterion': 'gini', 'max_depth': 8, 'min_samples_leaf': 1}
Exactitud CV (train): 0.890
Exactitud árbol podado en TEST: 0.890

Informe de clasificación (test):
              precision    recall  f1-score   support

        alto      0.760     0.679     0.717        84
        bajo      0.958     0.984     0.971       371
       medio      0.778     0.772     0.775       145

    accuracy                          0.890       600
   macro avg      0.832     0.812     0.821       600
weighted avg      0.887     0.890     0.888       600

Matriz de confusión (filas=real, columnas=predicho; orden ['alto', 'bajo', 'medio']):
[[ 57   1  26]
 [  0 365   6]
 [ 18  15 112]]

Importancia de características:
hora                         0.450
tipo_tramo_caminata          0.178
evento_campin                0.104
dia_semana                   0.099
lluvia                       0.079
tipo_tramo_troncal           0.057
minutos_base                 0.033
tipo_tramo_intermunicipal    0.000
```

### Lectura de resultados
- El árbol sin poda (profundidad 18) obtiene 0,842 en test: sobreajusta. El árbol podado por validación cruzada (profundidad 8) obtiene 0,890, frente a 0,618 de la línea base.
- La clase "bajo" se predice muy bien (F1 0,971). Las clases "alto" y "medio" se confunden entre sí (ver matriz), lo esperable porque sus umbrales son contiguos y hay ruido.
- La hora es la variable más influyente, seguida del tipo de tramo y los eventos.
- Limitación: los datos son sintéticos; la exactitud mide qué tan bien el árbol recupera las reglas de simulación, no el comportamiento real de TransMilenio.

## 3. Primeras líneas de las reglas aprendidas (`resultados/reglas_arbol.txt`)
```
|--- lluvia <= 0.50
|   |--- dia_semana <= 4.50
|   |   |--- hora <= 9.50
|   |   |   |--- hora <= 5.50
|   |   |   |   |--- evento_campin <= 0.50
|   |   |   |   |   |--- dia_semana <= 1.50
|   |   |   |   |   |   |--- minutos_base <= 7.00
|   |   |   |   |   |   |   |--- class: bajo
|   |   |   |   |   |   |--- minutos_base >  7.00
|   |   |   |   |   |   |   |--- dia_semana <= 0.50
|   |   |   |   |   |   |   |   |--- class: bajo
|   |   |   |   |   |   |   |--- dia_semana >  0.50
|   |   |   |   |   |   |   |   |--- class: bajo
|   |   |   |   |   |--- dia_semana >  1.50
|   |   |   |   |   |   |--- class: bajo
|   |   |   |   |--- evento_campin >  0.50
|   |   |   |   |   |--- class: medio
|   |   |   |--- hora >  5.50
|   |   |   |   |--- tipo_tramo_caminata <= 0.50
|   |   |   |   |   |--- tipo_tramo_troncal <= 0.50
|   |   |   |   |   |   |--- hora <= 6.50
|   |   |   |   |   |   |   |--- dia_semana <= 3.50
|   |   |   |   |   |   |   |   |--- class: alto
|   |   |   |   |   |   |   |--- dia_semana >  3.50
|   |   |   |   |   |   |   |   |--- class: medio
```

## 4. Prueba de predicción
Viernes 18:00, con lluvia y partido en El Campín: tramo intermunicipal → **alto**; troncal → **alto**; caminata → **medio**.

## 5. Archivos de evidencia
`resultados/metricas.txt`, `resultados/matriz_confusion.png`, `resultados/arbol.png`, `resultados/reglas_arbol.txt`.
