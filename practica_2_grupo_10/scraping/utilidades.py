"""
utilidades.py
-------------
Función común para guardar lo que extrae cada script de scraping.

En la Práctica 1 cada ejecución sobrescribía el CSV. Ahora cada captura
se AÑADE al CSV con dos columnas nuevas:
  - id_captura: número de la captura (1, 2, 3...)
  - fecha_hora: momento en que se hizo
Así podemos acumular varias capturas y comparar horas y días.
"""

import os
from datetime import datetime

import pandas as pd

CARPETA_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_BRUTOS = os.path.join(CARPETA_BASE, "datos", "brutos")


def guardar_csv(df, nombre_fichero):
    os.makedirs(CARPETA_BRUTOS, exist_ok=True)
    ruta = os.path.join(CARPETA_BRUTOS, nombre_fichero)

    anterior = None
    if os.path.exists(ruta):
        anterior = pd.read_csv(ruta, encoding="utf-8-sig", dtype=str)
        # Las capturas de la Práctica 1 no tenían estas columnas: son la captura 1
        if "id_captura" not in anterior.columns:
            anterior["id_captura"] = "1"
            anterior["fecha_hora"] = ""

    # Si lanzar_scraping.py nos pasa un id y una fecha, los usamos para que
    # todos los CSV de la misma captura compartan id. Si no, calculamos el siguiente.
    if "ID_CAPTURA" in os.environ:
        id_captura = int(os.environ["ID_CAPTURA"])
    elif anterior is not None:
        id_captura = int(pd.to_numeric(anterior["id_captura"]).max()) + 1
    else:
        id_captura = 1
    fecha_hora = os.environ.get("FECHA_CAPTURA", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    df = df.copy()
    df["id_captura"] = id_captura
    df["fecha_hora"] = fecha_hora

    if anterior is not None:
        df = pd.concat([anterior, df.astype(str)], ignore_index=True)

    df.to_csv(ruta, index=False, encoding="utf-8-sig")
    print(f"{nombre_fichero}: captura {id_captura} guardada ({ruta})")
