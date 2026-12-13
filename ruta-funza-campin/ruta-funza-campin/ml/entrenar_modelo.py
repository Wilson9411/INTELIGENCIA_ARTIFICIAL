"""Aprendizaje supervisado: árbol de decisión que predice la categoría de
retraso (bajo/medio/alto) de un tramo. Genera métricas y reglas en resultados/."""
import os
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score,
                             classification_report, confusion_matrix)
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(RAIZ, "data", "viajes_transporte.csv")
OUT = os.path.join(RAIZ, "resultados")
SEMILLA = 42
CARACT = ["tipo_tramo", "minutos_base", "dia_semana", "hora",
          "lluvia", "evento_campin"]


def cargar():
    df = pd.read_csv(CSV)
    X = pd.get_dummies(df[CARACT], columns=["tipo_tramo"])
    return X, df["retraso"]


def entrenar():
    os.makedirs(OUT, exist_ok=True)
    X, y = cargar()
    Xtr, Xte, ytr, yte = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEMILLA)

    base = DummyClassifier(strategy="most_frequent").fit(Xtr, ytr)
    acc_base = accuracy_score(yte, base.predict(Xte))

    sin_poda = DecisionTreeClassifier(random_state=SEMILLA).fit(Xtr, ytr)
    acc_sin_poda = accuracy_score(yte, sin_poda.predict(Xte))

    gs = GridSearchCV(
        DecisionTreeClassifier(random_state=SEMILLA),
        {"max_depth": [2, 3, 4, 5, 6, 8], "min_samples_leaf": [1, 5, 20],
         "criterion": ["gini", "entropy"]},
        cv=5, scoring="accuracy").fit(Xtr, ytr)
    modelo = gs.best_estimator_
    pred = modelo.predict(Xte)
    acc = accuracy_score(yte, pred)

    reglas = export_text(modelo, feature_names=list(X.columns))
    informe = classification_report(yte, pred, digits=3)
    cm = confusion_matrix(yte, pred, labels=modelo.classes_)
    imp = pd.Series(modelo.feature_importances_, index=X.columns
                    ).sort_values(ascending=False)

    with open(os.path.join(OUT, "metricas.txt"), "w", encoding="utf-8") as f:
        f.write(f"Filas train/test: {len(Xtr)}/{len(Xte)}\n")
        f.write(f"Exactitud línea base (clase mayoritaria): {acc_base:.3f}\n")
        f.write(f"Exactitud árbol sin poda: {acc_sin_poda:.3f} "
                f"(profundidad {sin_poda.get_depth()})\n")
        f.write(f"Mejores hiperparámetros (CV=5): {gs.best_params_}\n")
        f.write(f"Exactitud CV (train): {gs.best_score_:.3f}\n")
        f.write(f"Exactitud árbol podado en TEST: {acc:.3f}\n\n")
        f.write("Informe de clasificación (test):\n" + informe + "\n")
        f.write("Matriz de confusión (filas=real, columnas=predicho; "
                f"orden {list(modelo.classes_)}):\n{cm}\n\n")
        f.write("Importancia de características:\n" + imp.round(3).to_string())
    with open(os.path.join(OUT, "reglas_arbol.txt"), "w", encoding="utf-8") as f:
        f.write(reglas)

    ConfusionMatrixDisplay(cm, display_labels=modelo.classes_).plot(cmap="Blues")
    plt.title("Matriz de confusión (test)")
    plt.savefig(os.path.join(OUT, "matriz_confusion.png"), dpi=120,
                bbox_inches="tight")
    plt.close()
    plt.figure(figsize=(18, 8))
    plot_tree(modelo, feature_names=list(X.columns),
              class_names=list(modelo.classes_), filled=True, fontsize=7,
              max_depth=3)
    plt.savefig(os.path.join(OUT, "arbol.png"), dpi=110, bbox_inches="tight")
    plt.close()

    joblib.dump({"modelo": modelo, "columnas": list(X.columns)},
                os.path.join(OUT, "modelo_arbol.joblib"))
    return dict(acc=acc, acc_base=acc_base, acc_sin_poda=acc_sin_poda,
                cv=gs.best_score_, params=gs.best_params_)


def predecir(tipo_tramo, minutos_base, dia_semana, hora, lluvia, evento):
    """Predice la categoría de retraso de un tramo."""
    pack = joblib.load(os.path.join(OUT, "modelo_arbol.joblib"))
    fila = pd.DataFrame([{
        "minutos_base": minutos_base, "dia_semana": dia_semana, "hora": hora,
        "lluvia": lluvia, "evento_campin": evento,
        "tipo_tramo_caminata": tipo_tramo == "caminata",
        "tipo_tramo_intermunicipal": tipo_tramo == "intermunicipal",
        "tipo_tramo_troncal": tipo_tramo == "troncal"}])[pack["columnas"]]
    return pack["modelo"].predict(fila)[0]


if __name__ == "__main__":
    r = entrenar()
    print(open(os.path.join(OUT, "metricas.txt"), encoding="utf-8").read())
    print("\nEjemplo: viernes 18h, lluvia y partido en El Campín")
    for tipo, base in [("intermunicipal", 50), ("troncal", 8), ("caminata", 8)]:
        print(f"  {tipo:15s} -> retraso {predecir(tipo, base, 4, 18, 1, 1)}")
