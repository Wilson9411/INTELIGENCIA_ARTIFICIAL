import sys
from planificador import mejor_ruta, formatear

if __name__ == "__main__":
    origen = sys.argv[1] if len(sys.argv) > 1 else "funza"
    destino = sys.argv[2] if len(sys.argv) > 2 else "estadio_campin"
    print(formatear(*mejor_ruta(origen, destino)))
