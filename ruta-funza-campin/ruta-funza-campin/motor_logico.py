"""Mini motor de inferencia (encadenamiento hacia atrás con unificación).

Las variables se escriben con mayúscula inicial: "X", "Linea", "T".
Un hecho es una tupla: ("tramo", "portal_80", "av_cali", "B72", 6)
Una regla es (cabeza, [cuerpo...]) y se lee: cabeza :- cuerpo1, cuerpo2.
"""
import itertools

_contador = itertools.count()


def es_var(t):
    return isinstance(t, str) and t[:1].isupper()


def walk(t, s):
    while es_var(t) and t in s:
        t = s[t]
    return t


def unificar(a, b, s):
    a, b = walk(a, s), walk(b, s)
    if a == b:
        return s
    if es_var(a):
        return {**s, a: b}
    if es_var(b):
        return {**s, b: a}
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b):
        for x, y in zip(a, b):
            s = unificar(x, y, s)
            if s is None:
                return None
        return s
    return None


def renombrar(t, n):
    if es_var(t):
        return f"{t}_{n}"
    if isinstance(t, tuple):
        return tuple(renombrar(x, n) for x in t)
    return t


def resolver_termino(t, s):
    t = walk(t, s)
    if isinstance(t, tuple):
        return tuple(resolver_termino(x, s) for x in t)
    return t


class BaseConocimiento:
    def __init__(self):
        self.hechos = []
        self.reglas = []

    def hecho(self, *t):
        self.hechos.append(tuple(t))

    def regla(self, cabeza, *cuerpo):
        self.reglas.append((tuple(cabeza), [tuple(c) for c in cuerpo]))

    def consultar(self, meta, s=None):
        """Generador de sustituciones que satisfacen `meta`."""
        s = s or {}
        meta = tuple(meta)
        for h in self.hechos:
            s2 = unificar(meta, h, s)
            if s2 is not None:
                yield s2
        for cabeza, cuerpo in self.reglas:
            n = next(_contador)
            cabeza_r = renombrar(cabeza, n)
            cuerpo_r = [renombrar(c, n) for c in cuerpo]
            s2 = unificar(meta, cabeza_r, s)
            if s2 is not None:
                yield from self._conjuncion(cuerpo_r, s2)

    def _conjuncion(self, metas, s):
        if not metas:
            yield s
            return
        for s2 in self.consultar(metas[0], s):
            yield from self._conjuncion(metas[1:], s2)

    def todas(self, meta, *variables):
        """Devuelve lista de tuplas con el valor de `variables` por solución."""
        return [tuple(resolver_termino(v, s) for v in variables)
                for s in self.consultar(meta)]
