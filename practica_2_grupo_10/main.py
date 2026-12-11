"""
main.py
-------
Punto de entrada de la práctica. Uso:

    python main.py              -> limpieza + transformación + preguntas y gráficas
    python main.py --scraping   -> antes, lanza una nueva captura de las webs
                                   (necesita Firefox y añade filas a datos/brutos)
"""

import os
import sys

CARPETA = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(CARPETA, "analisis"))
sys.path.append(os.path.join(CARPETA, "scraping"))

import limpieza
import transformacion
import preguntas


def main():
    if "--scraping" in sys.argv:
        import lanzar_scraping
        lanzar_scraping.capturar_todo()

    print("\n### 1. Limpieza de datos")
    datos = limpieza.limpiar_todo()

    print("\n### 2. Transformación")
    maestra = transformacion.crear_tabla_maestra(datos)

    print("\n### 3. Preguntas y visualización")
    preguntas.responder_todo(maestra)


if __name__ == "__main__":
    main()
