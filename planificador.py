"""Búsqueda heurística A* (cap. 9) sobre la base de conocimiento lógica."""
import heapq
from base_conocimiento import construir_kb


def mejor_ruta(origen, destino, kb=None):
    kb = kb or construir_kb()
    pen = kb.todas(("penalizacion_transbordo", "P"), "P")[0][0]

    def h(n):
        r = kb.todas(("heuristica", n, "H"), "H")
        return r[0][0] if r else 0

    # estado = (nodo, linea con la que llegué)
    frontera = [(h(origen), 0, origen, None, [(origen, None, 0)])]
    visitados = {}
    while frontera:
        _, g, nodo, linea, camino = heapq.heappop(frontera)
        if nodo == destino:
            return g, camino
        if visitados.get((nodo, linea), float("inf")) <= g:
            continue
        visitados[(nodo, linea)] = g
        for sig, l2, t in kb.todas(("arco", nodo, "Y", "L", "T"), "Y", "L", "T"):
            extra = pen if (linea and l2 != linea and
                            "CAMINATA" != l2) else 0
            g2 = g + t + extra
            heapq.heappush(frontera, (g2 + h(sig), g2, sig, l2,
                                      camino + [(sig, l2, t + extra)]))
    return None, []


def formatear(g, camino):
    if g is None:
        return "No existe ruta."
    lineas = [f"Tiempo total estimado: {g} min"]
    for i, (nodo, linea, t) in enumerate(camino):
        if i == 0:
            lineas.append(f"  Inicio: {nodo}")
        else:
            lineas.append(f"  -> {nodo}  [{linea}, {t} min]")
    return "\n".join(lineas)
