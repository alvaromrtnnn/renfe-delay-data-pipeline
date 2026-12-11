"""
limpieza.py
-----------
Carga los 5 CSV de la Práctica 1 (carpeta datos/brutos) y los deja listos
para el análisis:
  - lee los id_tren como texto (para no perder los ceros a la izquierda),
  - convierte a número las columnas que venían como texto,
  - normaliza los nombres de las estaciones para poder cruzar las dos webs,
  - añade la provincia y la comunidad autónoma a cada estación,
  - separa las comunidades afectadas por cada obra o incidencia.

Los resultados se guardan en datos/limpios.
"""

import os
import unicodedata

import numpy as np
import pandas as pd

# Rutas de las carpetas (relativas a este fichero para que funcione
# se ejecute desde donde se ejecute)
CARPETA_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA_BRUTOS = os.path.join(CARPETA_BASE, "datos", "brutos")
CARPETA_LIMPIOS = os.path.join(CARPETA_BASE, "datos", "limpios")
CARPETA_AUX = os.path.join(CARPETA_BASE, "datos", "auxiliares")


# Provincia -> comunidad autónoma
# Los nombres de provincia son los mismos que usa AEMET en Clima_provincias,
# así el cruce con el clima es directo.
PROVINCIA_A_COMUNIDAD = {
    "Almería": "Andalucía", "Cádiz": "Andalucía", "Córdoba": "Andalucía",
    "Granada": "Andalucía", "Huelva": "Andalucía", "Jaén": "Andalucía",
    "Málaga": "Andalucía", "Sevilla": "Andalucía",
    "Huesca": "Aragón", "Teruel": "Aragón", "Zaragoza": "Aragón",
    "Asturias": "Asturias",
    "Cantabria": "Cantabria",
    "Ávila": "Castilla y León", "Burgos": "Castilla y León",
    "León": "Castilla y León", "Palencia": "Castilla y León",
    "Salamanca": "Castilla y León", "Segovia": "Castilla y León",
    "Soria": "Castilla y León", "Valladolid": "Castilla y León",
    "Zamora": "Castilla y León",
    "Albacete": "Castilla-La Mancha", "Ciudad Real": "Castilla-La Mancha",
    "Cuenca": "Castilla-La Mancha", "Guadalajara": "Castilla-La Mancha",
    "Toledo": "Castilla-La Mancha",
    "Barcelona": "Cataluña", "Girona": "Cataluña", "Lleida": "Cataluña",
    "Tarragona": "Cataluña",
    "Alacant/Alicante": "Comunidad Valenciana",
    "Castelló/Castellón": "Comunidad Valenciana",
    "València/Valencia": "Comunidad Valenciana",
    "Badajoz": "Extremadura", "Cáceres": "Extremadura",
    "A Coruña": "Galicia", "Lugo": "Galicia", "Ourense": "Galicia",
    "Pontevedra": "Galicia",
    "Madrid": "Madrid",
    "Murcia": "Murcia",
    "Navarra": "Navarra",
    "Araba/Álava": "País Vasco", "Bizkaia": "País Vasco",
    "Gipuzkoa": "País Vasco",
    "La Rioja": "La Rioja",
}

# Distintas formas de escribir la misma estación en las dos webs.
# La clave y el valor ya están normalizados (ver normalizar_estacion).
ALIAS_ESTACIONES = {
    "madrid pta atocha almudena grandes": "madrid puerta de atocha almudena grandes",
    "alicante alacant terminal": "alicante alacant",
    "bilbao intermod abando indalecio prieto": "bilbao abando indalecio prieto",
    "santiago de compostela daniel castelao": "santiago de compostela",
    "oviedo uvieu": "oviedo",
    "gijon sanz crespo": "gijon xixon",
    "san sebastian donostia": "san sebastian donostia",
    "feve leon": "leon",
}


def normalizar_estacion(nombre):
    """Pasa un nombre de estación a minúsculas, sin tildes ni signos,
    para que 'Madrid-Príncipe Pío' y 'Madrid - Príncipe Pio' sean iguales."""
    if pd.isna(nombre):
        return np.nan
    texto = str(nombre).lower().strip()
    # Quitamos las tildes (á -> a, ñ se queda como n)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    # Cambiamos guiones, barras, puntos y paréntesis por espacios
    for signo in ["-", "/", ".", "(", ")", "'"]:
        texto = texto.replace(signo, " ")
    texto = " ".join(texto.split())  # quita espacios repetidos
    texto = texto.replace(" apd", "")  # "(apd)" = apeadero
    return ALIAS_ESTACIONES.get(texto, texto)


def primer_numero(serie):
    """Extrae el primer número de un texto: '330 (AVE) / 300 (Avlo)' -> 330.
    Si no hay número (por ejemplo '—') devuelve NaN."""
    return pd.to_numeric(serie.astype(str).str.extract(r"(\d+)")[0], errors="coerce")


def tipo_electrificacion(tension):
    """Agrupa la columna 'tension' en categorías sencillas."""
    if pd.isna(tension):
        return "Desconocida"
    t = str(tension).lower()
    if "diésel" in t or "diesel" in t:
        return "Diésel"
    if "25.000" in t and "3.000" in t:
        return "Bitensión (25 kV / 3 kV)"
    if "25.000" in t:
        return "Eléctrico 25 kV (alta velocidad)"
    if "3.000" in t:
        return "Eléctrico 3 kV (convencional)"
    return "Desconocida"


def operador_desde_tipo(tipo):
    """Compañía que opera el tren a partir del tipo de servicio.
    En la muestra actual todos los servicios son de Renfe, pero si en
    nuevas capturas aparecen Iryo u Ouigo, quedarán bien clasificados."""
    t = str(tipo).upper()
    if "IRYO" in t:
        return "Iryo"
    if "OUIGO" in t:
        return "Ouigo"
    return "Renfe"



# Funciones de carga y limpieza de cada CSV
def leer_csv(nombre):
    ruta = os.path.join(CARPETA_BRUTOS, nombre)
    # Leemos todo como texto y luego convertimos cada columna a mano.
    # Si dejamos que pandas adivine, '2.200' (dos mil doscientos) se lee como 2.2
    return pd.read_csv(ruta, encoding="utf-8-sig", dtype=str)


def anadir_captura(df):
    """Las capturas antiguas no tenían fecha. Si falta, se rellena para
    que todos los ficheros tengan las columnas id_captura y fecha_hora."""
    if "fecha_hora" not in df.columns:
        df["fecha_hora"] = np.nan
    if "id_captura" not in df.columns:
        df["id_captura"] = 1
    df["fecha_hora"] = pd.to_datetime(df["fecha_hora"], errors="coerce")
    df["id_captura"] = pd.to_numeric(df["id_captura"], errors="coerce").fillna(1).astype(int)
    return df


def cargar_estaciones():
    """Tabla auxiliar estación normalizada -> provincia -> comunidad."""
    ruta = os.path.join(CARPETA_AUX, "estaciones_provincias.csv")
    est = pd.read_csv(ruta, encoding="utf-8-sig")
    est["comunidad"] = est["provincia"].map(PROVINCIA_A_COMUNIDAD)
    return est


def limpiar_trenes(estaciones):
    df = anadir_captura(leer_csv("Trenes_retraso_CSV.csv"))
    df["retraso"] = pd.to_numeric(df["retraso"], errors="coerce")
    df["tipo"] = df["tipo"].str.strip().str.upper()
    df["operador"] = df["tipo"].apply(operador_desde_tipo)
    df["origen_norm"] = df["origen"].apply(normalizar_estacion)
    df["destino_norm"] = df["destino"].apply(normalizar_estacion)

    # Provincia de origen y de destino
    prov = estaciones.set_index("estacion")["provincia"]
    df["provincia_origen"] = df["origen_norm"].map(prov)
    df["provincia_destino"] = df["destino_norm"].map(prov)

    # Si el mismo tren aparece dos veces en la misma captura, nos quedamos con uno
    df = df.drop_duplicates(subset=["id_captura", "id_tren"], keep="last")
    return df


def limpiar_material():
    df = leer_csv("Materiales_rodantes_CSV.csv")
    df = df.rename(columns={"nombre material": "nombre_material",
                            "velocidad máxima": "velocidad_maxima"})
    df = anadir_captura(df)

    # Velocidad y plazas: nos quedamos con el primer número
    df["velocidad_maxima"] = primer_numero(df["velocidad_maxima"])
    df["plazas"] = primer_numero(df["plazas"])

    # Potencia: '2.200' es dos mil doscientos (el punto separa miles)
    df["potencia"] = pd.to_numeric(
        df["potencia"].astype(str).str.replace(".", "", regex=False),
        errors="coerce")

    # Longitud y masa: '93,84' -> 93.84 (la coma es decimal)
    for col in ["longitud", "masa"]:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", ".", regex=False),
            errors="coerce")

    df["electrificacion"] = df["tension"].apply(tipo_electrificacion)
    # 'CAF / MACOSA' y 'CAF/MACOSA' son lo mismo
    df["fabricante"] = df["fabricante"].str.replace(" / ", "/", regex=False).str.strip()
    # Fabricante principal = el primero de la lista
    df["fabricante_principal"] = df["fabricante"].str.split("/").str[0].str.strip()
    # Serie del tren, por ejemplo 'Serie 449'
    df["serie"] = df["nombre_material"].str.extract(r"(Serie \d+\w*)")[0]

    # El material de un tren no cambia entre capturas: una fila por tren
    df = df.sort_values("id_captura").drop_duplicates("id_tren", keep="last")
    return df


def limpiar_rutas(estaciones):
    df = anadir_captura(leer_csv("Ruta_trenes_CSV.csv"))
    df["orden"] = pd.to_numeric(df["orden"], errors="coerce")
    df["numero_paradas"] = pd.to_numeric(df["numero_paradas"], errors="coerce")
    df["es_origen"] = df["es_origen"] == "True"
    df["es_destino"] = df["es_destino"] == "True"
    df["parada_norm"] = df["parada"].apply(normalizar_estacion)
    df = df.merge(estaciones, left_on="parada_norm", right_on="estacion", how="left")
    df = df.drop(columns="estacion")
    # Nos quedamos con la última captura de cada tren
    ultima = df.groupby("id_tren")["id_captura"].transform("max")
    df = df[df["id_captura"] == ultima]
    return df


def limpiar_clima():
    df = anadir_captura(leer_csv("Clima_provincias_CSV.csv"))
    df["provincia"] = df["provincia"].str.strip()
    for col in ["temperatura", "viento", "precipitaciones", "humedad"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["comunidad"] = df["provincia"].map(PROVINCIA_A_COMUNIDAD)
    return df


def limpiar_obras():
    """Una fila por (obra, comunidad afectada)."""
    df = anadir_captura(leer_csv("Obras_e_incidencias_CSV.csv"))
    # Las obras son "las activas ahora": usamos solo la última captura
    df = df[df["id_captura"] == df["id_captura"].max()]
    # Las comunidades vienen separadas por ' / ' o ' - '
    # (con espacios, para no partir 'Castilla-La Mancha')
    df["comunidad"] = df["ciudad"].str.replace(" / ", " - ", regex=False).str.split(" - ")
    df = df.explode("comunidad")
    df["comunidad"] = df["comunidad"].str.strip()
    return df


def limpiar_todo(guardar=True):
    """Ejecuta toda la limpieza y devuelve un diccionario de DataFrames."""
    estaciones = cargar_estaciones()
    datos = {
        "trenes": limpiar_trenes(estaciones),
        "material": limpiar_material(),
        "rutas": limpiar_rutas(estaciones),
        "clima": limpiar_clima(),
        "obras": limpiar_obras(),
        "estaciones": estaciones,
    }

    if guardar:
        os.makedirs(CARPETA_LIMPIOS, exist_ok=True)
        for nombre, df in datos.items():
            if nombre == "estaciones":
                continue
            df.to_csv(os.path.join(CARPETA_LIMPIOS, f"{nombre}_limpio.csv"),
                      index=False, encoding="utf-8-sig")
        print(f"CSV limpios guardados en {CARPETA_LIMPIOS}")
    return datos


if __name__ == "__main__":
    limpiar_todo()
