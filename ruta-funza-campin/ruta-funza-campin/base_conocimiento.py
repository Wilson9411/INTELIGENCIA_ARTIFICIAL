"""Base de conocimiento (reglas lógicas) del sistema de transporte
Funza -> Estadio El Campín (Bogotá).

IMPORTANTE: los tiempos son ESTIMACIONES para el ejercicio académico.
Las estaciones/servicios troncales vienen de la información pública de
TransMilenio (servicios B72/C30/H72... en Movistar Arena; E42/G11... en
Campín-UAN). Verifica y ajusta con TransMiApp o transmilenio.gov.co.
"""
from motor_logico import BaseConocimiento


def construir_kb():
    kb = BaseConocimiento()

    # ---- HECHOS: tramo(Origen, Destino, Linea, Minutos) ----
    # Intermunicipal Funza -> Bogotá
    kb.hecho("tramo", "funza", "portal_80", "INTERMUNICIPAL_80", 50)
    kb.hecho("tramo", "funza", "portal_americas", "INTERMUNICIPAL_AMERICAS", 65)

    # Troncal Calle 80 -> NQS Central (servicio directo B72)
    kb.hecho("tramo", "portal_80", "av_cali", "B72", 6)
    kb.hecho("tramo", "av_cali", "boyaca", "B72", 4)
    kb.hecho("tramo", "boyaca", "av_68", "B72", 4)
    kb.hecho("tramo", "av_68", "movistar_arena", "B72", 8)

    # Troncal Américas -> NQS Central (servicio directo E42)
    kb.hecho("tramo", "portal_americas", "marsella", "E42", 4)
    kb.hecho("tramo", "marsella", "bandera", "E42", 5)
    kb.hecho("tramo", "bandera", "campin_uan", "E42", 22)

    # Caminata entre estaciones vecinas y hacia el estadio
    kb.hecho("tramo", "movistar_arena", "campin_uan", "CAMINATA", 6)
    kb.hecho("tramo", "movistar_arena", "estadio_campin", "CAMINATA", 8)
    kb.hecho("tramo", "campin_uan", "estadio_campin", "CAMINATA", 6)

    # Líneas que se recorren en ambos sentidos
    for linea in ("B72", "E42", "CAMINATA", "INTERMUNICIPAL_80",
                  "INTERMUNICIPAL_AMERICAS"):
        kb.hecho("bidireccional", linea)

    # Costo de cambiar de línea (espera + transbordo)
    kb.hecho("penalizacion_transbordo", 5)

    # Heurística (minutos mínimos estimados hasta el estadio; admisible)
    for nodo, h in [("funza", 50), ("portal_80", 20), ("av_cali", 14),
                    ("boyaca", 10), ("av_68", 8), ("movistar_arena", 8),
                    ("portal_americas", 28), ("marsella", 28),
                    ("bandera", 20), ("campin_uan", 6),
                    ("estadio_campin", 0)]:
        kb.hecho("heuristica", nodo, h)

    # ---- REGLAS ----
    # arco(X,Y,L,T) :- tramo(X,Y,L,T).
    kb.regla(("arco", "X", "Y", "L", "T"), ("tramo", "X", "Y", "L", "T"))
    # arco(X,Y,L,T) :- tramo(Y,X,L,T), bidireccional(L).
    kb.regla(("arco", "X", "Y", "L", "T"),
             ("tramo", "Y", "X", "L", "T"), ("bidireccional", "L"))
    # conectado(X,Y) :- arco(X,Y,_,_).
    kb.regla(("conectado", "X", "Y"), ("arco", "X", "Y", "L", "T"))
    return kb
