"""
lanzar_scraping.py
------------------
Lanza los 4 scripts de scraping seguidos, con el MISMO id de captura y la
misma fecha, para que los trenes, su material y el clima se puedan cruzar.

Uso: python scraping/lanzar_scraping.py   (o python main.py --scraping)
"""

import os
import runpy
from datetime import datetime

import pandas as pd

from utilidades import CARPETA_BRUTOS

CARPETA = os.path.dirname(os.path.abspath(__file__))

# Primero los trenes y su material: así coinciden los mismos trenes en circulación
SCRIPTS = [
    "trenes_retraso_scraping.py",
    "material_rodante_y_ruta_scraping.py",
    "clima_provincias_scraping.py",
    "obras_e_incidencias_scraping.py",
]


def siguiente_id_captura():
    ruta = os.path.join(CARPETA_BRUTOS, "Trenes_retraso_CSV.csv")
    if not os.path.exists(ruta):
        return 1
    df = pd.read_csv(ruta, encoding="utf-8-sig", dtype=str)
    if "id_captura" not in df.columns:
        return 2  # lo que ya hay es la captura 1 de la Práctica 1
    return int(pd.to_numeric(df["id_captura"]).max()) + 1


def capturar_todo():
    os.environ["ID_CAPTURA"] = str(siguiente_id_captura())
    os.environ["FECHA_CAPTURA"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"Captura {os.environ['ID_CAPTURA']} - {os.environ['FECHA_CAPTURA']}")

    for script in SCRIPTS:
        print(f"\n>>> Ejecutando {script}")
        try:
            runpy.run_path(os.path.join(CARPETA, script), run_name="__main__")
        except Exception as e:
            # Si una web falla, seguimos con las demás
            print(f"Error en {script}: {e}")

    del os.environ["ID_CAPTURA"]
    del os.environ["FECHA_CAPTURA"]


if __name__ == "__main__":
    capturar_todo()
