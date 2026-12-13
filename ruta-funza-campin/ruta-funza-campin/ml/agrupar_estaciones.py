"""Aprendizaje NO supervisado (cap. 16): K-means y agrupamiento jerárquico
sobre la demanda por estación/hora. Elige k con silueta y codo (inercia)."""
import os
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (adjusted_rand_score, davies_bouldin_score,
                             silhouette_score)
from sklearn.preprocessing import StandardScaler

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(RAIZ, "data", "demanda_estaciones.csv")
OUT = os.path.join(RAIZ, "resultados_no_supervisado")
SEMILLA = 42
CARACT = ["pasajeros_hora", "ocupacion_pct", "espera_min", "velocidad_kmh"]


def nombrar(centros):
    """Etiqueta cada clúster según su demanda media (menor -> mayor)."""
    orden = centros["pasajeros_hora"].sort_values().index.tolist()
    nombres = ["valle", "pico", "saturación/evento"]
    return {c: nombres[i] for i, c in enumerate(orden)} if len(orden) == 3 \
        else {c: f"grupo_{c}" for c in orden}


def ejecutar(k_elegido=3):
    os.makedirs(OUT, exist_ok=True)
    df = pd.read_csv(CSV)
    X = StandardScaler().fit_transform(df[CARACT])

    ks = range(2, 9)
    inercias, siluetas = [], []
    for k in ks:
        km = KMeans(n_clusters=k, n_init=10, random_state=SEMILLA).fit(X)
        inercias.append(km.inertia_)
        siluetas.append(silhouette_score(X, km.labels_))
    k_silueta = list(ks)[int(np.argmax(siluetas))]
    # Decisión: si la silueta de k_elegido está a menos de 0,05 de la máxima
    # (diferencia no significativa), se prefiere k_elegido por interpretabilidad
    # (separa 'evento' de 'pico'); si no, se usa el k de mayor silueta.
    s_max, s_el = max(siluetas), siluetas[list(ks).index(k_elegido)]
    k_opt = k_elegido if s_max - s_el < 0.05 else k_silueta

    km = KMeans(n_clusters=k_opt, n_init=10, random_state=SEMILLA).fit(X)
    df["cluster"] = km.labels_
    jer = AgglomerativeClustering(n_clusters=k_opt, linkage="ward").fit(X)
    df["cluster_jerarquico"] = jer.labels_

    centros = df.groupby("cluster")[CARACT].mean().round(1)
    centros["tamaño"] = df["cluster"].value_counts().sort_index()
    nombres = nombrar(centros)
    centros["interpretacion"] = centros.index.map(nombres)
    df["perfil"] = df["cluster"].map(nombres)

    res = dict(
        k_opt=k_opt, k_silueta=k_silueta,
        silueta=silhouette_score(X, km.labels_),
        davies_bouldin=davies_bouldin_score(X, km.labels_),
        ari_kmeans=adjusted_rand_score(df["regimen_simulado"], km.labels_),
        ari_jerarquico=adjusted_rand_score(df["regimen_simulado"], jer.labels_),
        ari_kmeans_vs_jer=adjusted_rand_score(km.labels_, jer.labels_),
        silueta_por_k=dict(zip(ks, np.round(siluetas, 3))),
    )
    tabla_cruzada = pd.crosstab(df["perfil"], df["regimen_simulado"])
    campin = df[df["estacion"].isin(["movistar_arena", "campin_uan"])]
    por_estacion = pd.crosstab(df["estacion"], df["perfil"], normalize="index"
                               ).round(2)

    with open(os.path.join(OUT, "metricas_agrupamiento.txt"), "w",
              encoding="utf-8") as f:
        f.write(f"k con mayor silueta: {res['k_silueta']}; k elegido: {res['k_opt']} (diferencia de silueta < 0,05 e interpretabilidad)\n")
        f.write(f"Silueta por k: {res['silueta_por_k']}\n")
        f.write(f"Silueta K-means: {res['silueta']:.3f}\n")
        f.write(f"Índice Davies-Bouldin (menor es mejor): {res['davies_bouldin']:.3f}\n")
        f.write(f"ARI K-means vs régimen simulado: {res['ari_kmeans']:.3f}\n")
        f.write(f"ARI jerárquico vs régimen simulado: {res['ari_jerarquico']:.3f}\n")
        f.write(f"ARI K-means vs jerárquico: {res['ari_kmeans_vs_jer']:.3f}\n\n")
        f.write("Centroides (en unidades originales):\n" + centros.to_string() + "\n\n")
        f.write("Perfil vs régimen simulado (validación externa):\n" +
                tabla_cruzada.to_string() + "\n\n")
        f.write("Proporción de cada perfil por estación:\n" +
                por_estacion.to_string() + "\n")
    df.to_csv(os.path.join(OUT, "demanda_con_clusters.csv"), index=False)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(list(ks), inercias, "o-"); ax[0].set_title("Método del codo")
    ax[0].set_xlabel("k"); ax[0].set_ylabel("Inercia")
    ax[1].plot(list(ks), siluetas, "o-", color="tab:green")
    ax[1].axvline(k_opt, ls="--", color="gray")
    ax[1].set_title("Coeficiente de silueta"); ax[1].set_xlabel("k")
    plt.tight_layout(); plt.savefig(os.path.join(OUT, "codo_silueta.png"), dpi=120)
    plt.close()

    p = PCA(n_components=2, random_state=SEMILLA).fit(X)
    Z = p.transform(X)
    plt.figure(figsize=(6.5, 5))
    for c in sorted(df["cluster"].unique()):
        m = df["cluster"] == c
        plt.scatter(Z[m, 0], Z[m, 1], s=8, label=nombres[c])
    plt.legend(); plt.title(f"K-means (k={k_opt}) proyectado con PCA "
                            f"({p.explained_variance_ratio_.sum():.0%} var.)")
    plt.xlabel("PC1"); plt.ylabel("PC2")
    plt.savefig(os.path.join(OUT, "clusters_pca.png"), dpi=120,
                bbox_inches="tight"); plt.close()

    joblib.dump(dict(kmeans=km, nombres=nombres,
                     scaler=StandardScaler().fit(df[CARACT])),
                os.path.join(OUT, "modelo_kmeans.joblib"))
    return res, centros


if __name__ == "__main__":
    ejecutar()
    print(open(os.path.join(OUT, "metricas_agrupamiento.txt"),
               encoding="utf-8").read())
