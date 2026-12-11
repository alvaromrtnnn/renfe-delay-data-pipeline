"""
preguntas.py
------------
Responde a las preguntas de análisis con tablas (que se muestran por
pantalla) y gráficas (que se guardan en la carpeta graficas/).

Preguntas:
  P1. ¿Qué compañía y qué tipo de servicio acumulan más retraso?
  P2. ¿Influye el material rodante (fabricante, electrificación, velocidad)?
  P3. ¿Se retrasan más los trenes que pasan por zonas con obras?
  P4. ¿Hay relación entre el clima del recorrido y el retraso?
  P5. ¿A qué hora hay más retraso? (solo si hay varias capturas con fecha)
"""

import os
import matplotlib
matplotlib.use("Agg")  # para guardar las gráficas sin abrir ventanas
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

from limpieza import CARPETA_BASE

CARPETA_GRAFICAS = os.path.join(CARPETA_BASE, "graficas")

# Para que las tablas se vean enteras en la terminal
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

# Colores: uno principal para todo y un gris para lo "no destacado"
AZUL = "#257de0"
GRIS = "#b0b0b0"
TEXTO = "#191919"

plt.rcParams.update({
    "axes.grid": True,
    "axes.edgecolor": "#cccccc",
    "axes.axisbelow": True,
    "grid.color": "#ececec",
    "axes.titleweight": "bold",
})
np.random.seed(0)  # pa que los puntos salgan siempre igual


def guardar(fig, nombre):
    os.makedirs(CARPETA_GRAFICAS, exist_ok=True)
    ruta = os.path.join(CARPETA_GRAFICAS, nombre)
    fig.tight_layout()
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    print(f"   Gráfica guardada: graficas/{nombre}")


def titulo(texto):
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


def resumen_retraso(df, columna):
    """Tabla con nº de trenes, retraso medio y mediano y % de puntualidad
    para cada valor de 'columna'."""
    tabla = df.groupby(columna, observed=True).agg(
        num_trenes=("retraso", "count"),
        retraso_medio=("retraso", "mean"),
        retraso_mediano=("retraso", "median"),
        porcentaje_puntual=("puntual", "mean"),
    )
    tabla["porcentaje_puntual"] = (tabla["porcentaje_puntual"] * 100).round(1)
    tabla["retraso_medio"] = tabla["retraso_medio"].round(1)
    return tabla.sort_values("retraso_medio", ascending=False)


# ---------------------------------------------------------------------------
# P1. Compañías y tipos de servicio
# ---------------------------------------------------------------------------
def p1_companias(maestra):
    titulo("P1. ¿Qué compañía y qué tipo de servicio acumulan más retraso?")

    por_operador = resumen_retraso(maestra, "operador")
    print("\nPor compañía:")
    print(por_operador)
    if len(por_operador) == 1:
        print("   Nota: en esta captura todos los trenes son de "
              f"{por_operador.index[0]}, así que comparamos sus tipos de servicio.")
    por_tipo = resumen_retraso(maestra, "tipo")
    print("\nPor tipo de servicio:")
    print(por_tipo)

    # Gráfica 1: retraso medio por tipo (barras horizontales ordenadas)
    fig, ax = plt.subplots(figsize=(8, 5))
    datos = por_tipo.sort_values("retraso_medio")
    datos["retraso_medio"].plot(kind="barh", ax=ax, color=AZUL, width=0.6)
    ax.set_ylabel("")
    ax.set_ylim(-1, len(datos) - 0.5)
    for i, (valor, n) in enumerate(zip(datos["retraso_medio"], datos["num_trenes"])):
        ax.text(valor + 0.2, i, f"{valor} min  (n={n})", va="center", fontsize=9, color=TEXTO)
    ax.axvline(maestra["retraso"].mean(), color=GRIS, linestyle="--", linewidth=1)
    ax.text(maestra["retraso"].mean(), -0.9, " media general",
            color="#666666", fontsize=8)
    ax.set_xlabel("Retraso medio (minutos)")
    ax.set_title("Retraso medio por tipo de servicio")
    ax.set_xlim(0, datos["retraso_medio"].max() * 1.35)
    guardar(fig, "p1_retraso_medio_por_tipo.png")

    # Gráfica 2: distribución del retraso por tipo (boxplot)
    orden = por_tipo.index.tolist()[::-1]
    fig = plt.figure(figsize=(9, 5))
    ax = plt.gca()
    # una columna por tipo y boxplot de todas a la vez
    por_columnas = maestra.set_index("tipo", append=True)["retraso"].unstack()
    por_columnas[orden].plot(kind="box", ax=ax, vert=False, color=AZUL, widths=0.8,
                             showfliers=False, patch_artist=True,
                             boxprops={"facecolor": "#d2e3f7", "edgecolor": AZUL})
    # encima, un punto por tren (con un pelín de ruido pa que no se apilen)
    altura = maestra["tipo"].map({tipo: i for i, tipo in enumerate(orden, start=1)})
    altura = altura + np.random.uniform(-0.1, 0.1, len(maestra))
    ax.plot(maestra["retraso"], altura, "o", color=AZUL, markersize=3, alpha=0.6)
    ax.yaxis.grid(False)
    ax.set_xlabel("Retraso (minutos)")
    ax.set_ylabel("")
    ax.set_title("Distribución del retraso por tipo de servicio")
    guardar(fig, "p1_distribucion_retraso_por_tipo.png")
    return por_tipo


# ---------------------------------------------------------------------------
# P2. Material rodante
# ---------------------------------------------------------------------------
def p2_material(maestra):
    titulo("P2. ¿Influye el material rodante en el retraso?")
    con_material = maestra.dropna(subset=["electrificacion"])
    print(f"(Trenes con ficha de material: {len(con_material)} de {len(maestra)})")

    por_electr = resumen_retraso(con_material, "electrificacion")
    por_fabricante = resumen_retraso(con_material, "fabricante_principal")
    print("\nPor electrificación:")
    print(por_electr)
    print("\nPor fabricante principal:")
    print(por_fabricante)
    print("\nCorrelación del retraso con las variables técnicas:")
    print(con_material[["retraso", "velocidad_maxima", "plazas", "potencia",
                        "longitud", "masa"]].corr()["retraso"].round(2))

    fig, ejes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, tabla, nombre in [(ejes[0], por_electr, "Electrificación"),
                              (ejes[1], por_fabricante, "Fabricante principal")]:
        datos = tabla.sort_values("retraso_medio")
        datos["retraso_medio"].plot(kind="barh", ax=ax, color=AZUL, width=0.6)
        ax.set_ylabel("")
        for i, (valor, n) in enumerate(zip(datos["retraso_medio"], datos["num_trenes"])):
            ax.text(valor + 0.2, i, f"{valor}  (n={n})", va="center", fontsize=9)
        ax.set_xlim(0, datos["retraso_medio"].max() * 1.4)
        ax.set_xlabel("Retraso medio (min)")
        ax.set_title(nombre)
    guardar(fig, "p2_retraso_por_material.png")
    return por_electr, por_fabricante


# ---------------------------------------------------------------------------
# P3. Obras e incidencias
# ---------------------------------------------------------------------------
def p3_obras(maestra):
    titulo("P3. ¿Se retrasan más los trenes que pasan por zonas con obras?")

    datos = maestra.copy()
    datos["tramo"] = datos["pasa_por_tramo_obras"].map(
        {True: "Pasa por un tramo en obras", False: "No pasa por tramos en obras"})
    por_tramo = resumen_retraso(datos, "tramo")
    print("\nSegún si alguna estación del tren está en un tramo con obras:")
    print(por_tramo)

    # Agrupamos el nº de obras en la comunidad en tres niveles
    datos["nivel_obras"] = pd.cut(datos["num_obras"], bins=[-1, 2, 5, 100],
                                  labels=["0-2 obras", "3-5 obras", "6 o más obras"])
    por_nivel = resumen_retraso(datos, "nivel_obras").sort_index()
    print("\nSegún cuántas obras activas hay en las comunidades que atraviesa:")
    print(por_nivel)

    fig = plt.figure(figsize=(12, 5))
    ejes = [plt.subplot(1, 2, 1), plt.subplot(1, 2, 2)]
    por_columnas = datos.set_index("tramo", append=True)["retraso"].unstack()
    por_columnas.plot(kind="box", ax=ejes[0], color=AZUL, widths=0.8,
                      showfliers=False, patch_artist=True,
                      boxprops={"facecolor": "#d2e3f7", "edgecolor": AZUL})
    posicion = datos["pasa_por_tramo_obras"].astype(int) + 1  # 1 = no pasa, 2 = pasa
    posicion = posicion + np.random.uniform(-0.1, 0.1, len(datos))
    ejes[0].plot(posicion, datos["retraso"], "o", color=AZUL, markersize=3, alpha=0.6)
    ejes[0].xaxis.grid(False)
    ejes[0].set_xlabel("")
    ejes[0].set_ylabel("Retraso (min)")
    ejes[0].set_title("Retraso según el paso por tramos en obras")

    por_nivel["retraso_medio"].plot(kind="bar", ax=ejes[1], color=AZUL, width=0.6, rot=0)
    ejes[1].set_xlabel("")
    for i, (valor, n) in enumerate(zip(por_nivel["retraso_medio"], por_nivel["num_trenes"])):
        ejes[1].text(i, valor + 0.2, f"{valor} min\n(n={n})", ha="center", fontsize=9)
    ejes[1].set_ylim(0, por_nivel["retraso_medio"].max() * 1.3)
    ejes[1].set_ylabel("Retraso medio (min)")
    ejes[1].set_title("Retraso según las obras en sus comunidades")
    guardar(fig, "p3_retraso_y_obras.png")
    return por_tramo, por_nivel


# ---------------------------------------------------------------------------
# P4. Clima
# ---------------------------------------------------------------------------
def p4_clima(maestra):
    titulo("P4. ¿Hay relación entre el clima del recorrido y el retraso?")
    datos = maestra.dropna(subset=["lluvia_max"]).copy()
    datos["lluvia"] = datos["llueve_en_ruta"].map({True: "Llueve en alguna provincia",
                                                   False: "No llueve en el recorrido"})
    print(resumen_retraso(datos, "lluvia"))
    print("\nCorrelación del retraso con el clima:")
    print(datos[["retraso", "lluvia_max", "viento_max", "temperatura_media",
                 "humedad_media"]].corr()["retraso"].round(2))

    fig, ejes = plt.subplots(1, 2, figsize=(12, 5))
    datos.plot(kind="scatter", x="lluvia_max", y="retraso", ax=ejes[0], color=AZUL, s=40,
               edgecolor="white", linewidth=1.5)
    ejes[0].set_xlabel("Lluvia máxima en las provincias del recorrido (mm)")
    ejes[0].set_ylabel("Retraso (min)")
    ejes[0].set_title("Lluvia frente a retraso")

    datos.plot(kind="scatter", x="viento_max", y="retraso", ax=ejes[1], color=AZUL, s=40,
               edgecolor="white", linewidth=1.5)
    ejes[1].set_xlabel("Viento máximo en las provincias del recorrido")
    ejes[1].set_ylabel("Retraso (min)")
    ejes[1].set_title("Viento frente a retraso")
    guardar(fig, "p4_clima_vs_retraso.png")

# ---------------------------------------------------------------------------
# P5. Evolución por hora (necesita varias capturas)
# ---------------------------------------------------------------------------
def p5_por_hora(maestra):
    titulo("P5. ¿A qué hora del día hay más retraso?")
    datos = maestra.dropna(subset=["fecha_hora"])
    if datos["id_captura"].nunique() < 2 or datos["hora"].nunique() < 2:
        print("   Se necesitan al menos 2 capturas con fecha y hora distintas.")
        print("   Ejecutad el scraping varias veces (python main.py --scraping) y repetid.")
        return

    por_hora = datos.groupby("hora").agg(num_trenes=("retraso", "count"),
                                         retraso_medio=("retraso", "mean")).round(1)
    print(por_hora)
    fig, ax = plt.subplots(figsize=(9, 5))
    por_hora["retraso_medio"].plot(kind="line", ax=ax, color=AZUL, linewidth=2,
                                   marker="o", markersize=8)
    ax.set_xlabel("Hora de la captura")
    ax.set_ylabel("Retraso medio (min)")
    ax.set_title("Retraso medio según la hora del día")
    ax.set_ylim(bottom=0)
    guardar(fig, "p5_retraso_por_hora.png")


def responder_todo(maestra):
    print(f"\nTrenes analizados: {len(maestra)} | "
          f"Retraso medio general: {maestra['retraso'].mean():.1f} min | "
          f"Puntuales (<= 5 min): {maestra['puntual'].mean() * 100:.1f} %")
    p1_companias(maestra)
    p2_material(maestra)
    p3_obras(maestra)
    p4_clima(maestra)
    p5_por_hora(maestra)
