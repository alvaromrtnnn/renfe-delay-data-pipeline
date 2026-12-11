"""
transformacion.py
-----------------
Junta los 5 recursos limpios en una TABLA MAESTRA con una fila por tren
(y por captura). Para cada tren se añade:
  - su material rodante (fabricante, velocidad, electrificación...),
  - un resumen de su recorrido (paradas, provincias y comunidades),
  - cuántas obras e incidencias hay en las comunidades por las que pasa
    y si pasa por un tramo concreto en obras,
  - el clima en las provincias por las que pasa (lluvia y viento máximos,
    temperatura y humedad medias).
"""

import os
import pandas as pd

from limpieza import CARPETA_LIMPIOS, PROVINCIA_A_COMUNIDAD, normalizar_estacion


def provincias_por_tren(trenes, rutas):
    """Tabla larga (id_tren, provincia) con todas las provincias por las
    que pasa cada tren: las de su ruta más las de su origen y destino."""
    de_ruta = rutas[["id_tren", "provincia"]]
    de_origen = trenes[["id_tren", "provincia_origen"]].rename(
        columns={"provincia_origen": "provincia"})
    de_destino = trenes[["id_tren", "provincia_destino"]].rename(
        columns={"provincia_destino": "provincia"})

    tabla = pd.concat([de_ruta, de_origen, de_destino])
    tabla = tabla.dropna().drop_duplicates()
    tabla["comunidad"] = tabla["provincia"].map(PROVINCIA_A_COMUNIDAD)
    return tabla


def resumen_rutas(rutas, tren_prov):
    """Número de paradas, provincias y comunidades de cada tren."""
    paradas = rutas.groupby("id_tren").agg(num_paradas=("parada", "count"))

    territorios = tren_prov.groupby("id_tren").agg(
        num_provincias=("provincia", "nunique"),
        num_comunidades=("comunidad", "nunique"),
        comunidades=("comunidad", lambda c: "; ".join(sorted(set(c)))),
    )
    return paradas.join(territorios, how="outer").reset_index()


def lugares_de_obra(titulo):
    """Saca los lugares que aparecen en el título de una obra.
    'Obras Miranda de Ebro-Logroño' -> ['miranda de ebro', 'logrono']"""
    texto = str(titulo).replace("...", "")
    for prefijo in ["Suspendida la circulación en la línea de alta velocidad",
                    "Restablecimiento tramo", "Obras en la línea", "Obras en", "Obras",
                    "autopista ferroviaria"]:
        texto = texto.replace(prefijo, "")
    trozos = texto.replace(" - ", "-").split("-")
    return [normalizar_estacion(t) for t in trozos if t.strip()]


def estaciones_por_tren(trenes, rutas):
    """Tabla larga (id_tren, estacion) con todas las estaciones conocidas
    de cada tren: las de la ruta más el origen y el destino."""
    tabla = pd.concat([
        rutas[["id_tren", "parada_norm"]].rename(columns={"parada_norm": "estacion"}),
        trenes[["id_tren", "origen_norm"]].rename(columns={"origen_norm": "estacion"}),
        trenes[["id_tren", "destino_norm"]].rename(columns={"destino_norm": "estacion"}),
    ])
    return tabla.dropna().drop_duplicates()


def obras_por_tren(obras, tren_prov, tren_est):
    """Dos medidas de cómo afectan las obras a cada tren:
      1) num_obras / num_incidencias: avisos activos en las COMUNIDADES
         por las que pasa (medida amplia).
      2) pasa_por_tramo_obras: alguna estación del tren coincide con un
         lugar nombrado en el título de la obra (medida más precisa).
    """
    # --- 1) Por comunidad ---
    comunidades_tren = tren_prov[["id_tren", "comunidad"]].drop_duplicates()
    cruce = comunidades_tren.merge(obras[["numero", "tipo", "comunidad"]],
                                   on="comunidad", how="inner")
    # Una misma obra puede afectar a varias comunidades del recorrido:
    # la contamos una sola vez por tren
    cruce = cruce.drop_duplicates(subset=["id_tren", "numero"])

    tabla = pd.crosstab(cruce["id_tren"], cruce["tipo"])
    tabla = tabla.rename(columns={"Obra": "num_obras", "Incidencia": "num_incidencias"})
    for col in ["num_obras", "num_incidencias"]:
        if col not in tabla.columns:
            tabla[col] = 0
    tabla = tabla[["num_obras", "num_incidencias"]].reset_index()

    # --- 2) Por tramo (lugares del título) ---
    lugares = obras.drop_duplicates("numero")[["numero", "titulo"]].copy()
    lugares["lugar"] = lugares["titulo"].apply(lugares_de_obra)
    lugares = lugares.explode("lugar")

    afectados = set()
    for _, fila in tren_est.iterrows():
        for lugar in lugares["lugar"]:
            # 'zaragoza' coincide con 'zaragoza delicias', 'zaragoza goya'...
            if fila["estacion"] == lugar or fila["estacion"].startswith(lugar + " "):
                afectados.add(fila["id_tren"])
    tabla_tramo = pd.DataFrame({"id_tren": tren_est["id_tren"].unique()})
    tabla_tramo["pasa_por_tramo_obras"] = tabla_tramo["id_tren"].isin(afectados)

    return tabla.merge(tabla_tramo, on="id_tren", how="outer")


def clima_por_tren(trenes, clima, tren_prov):
    """Clima en las provincias del recorrido, en la misma captura."""
    tren_captura = trenes[["id_captura", "id_tren"]]
    cruce = tren_captura.merge(tren_prov[["id_tren", "provincia"]], on="id_tren")
    cruce = cruce.merge(clima, on=["id_captura", "provincia"], how="inner")

    return cruce.groupby(["id_captura", "id_tren"]).agg(
        lluvia_max=("precipitaciones", "max"),
        viento_max=("viento", "max"),
        temperatura_media=("temperatura", "mean"),
        humedad_media=("humedad", "mean"),
    ).reset_index()


def crear_tabla_maestra(datos, guardar=True):
    trenes = datos["trenes"]
    material = datos["material"]
    rutas = datos["rutas"]

    tren_prov = provincias_por_tren(trenes, rutas)
    tren_est = estaciones_por_tren(trenes, rutas)

    columnas_material = ["id_tren", "nombre_material", "serie", "fabricante",
                         "fabricante_principal", "velocidad_maxima", "plazas",
                         "potencia", "longitud", "masa", "electrificacion"]

    maestra = trenes.merge(material[columnas_material], on="id_tren", how="left")
    maestra = maestra.merge(resumen_rutas(rutas, tren_prov), on="id_tren", how="left")
    maestra = maestra.merge(obras_por_tren(datos["obras"], tren_prov, tren_est), on="id_tren", how="left")
    maestra = maestra.merge(clima_por_tren(trenes, datos["clima"], tren_prov),
                            on=["id_captura", "id_tren"], how="left")

    # Los trenes que no cruzan ninguna comunidad con obras tienen 0, no NaN
    maestra[["num_obras", "num_incidencias"]] = maestra[["num_obras", "num_incidencias"]].fillna(0).astype(int)
    maestra["pasa_por_obras"] = maestra["num_obras"] > 0
    maestra["pasa_por_tramo_obras"] = maestra["pasa_por_tramo_obras"].fillna(False).astype(bool)
    maestra["pasa_por_incidencia"] = maestra["num_incidencias"] > 0

    # Variables derivadas útiles para las preguntas
    maestra["puntual"] = maestra["retraso"] <= 5      # criterio: 5 minutos o menos
    maestra["llueve_en_ruta"] = maestra["lluvia_max"] > 0
    maestra["hora"] = maestra["fecha_hora"].dt.hour
    maestra["dia_semana"] = maestra["fecha_hora"].dt.day_name()

    if guardar:
        ruta = os.path.join(CARPETA_LIMPIOS, "tabla_maestra.csv")
        maestra.to_csv(ruta, index=False, encoding="utf-8-sig")
        print(f"Tabla maestra guardada en {ruta} ({len(maestra)} filas)")
    return maestra

