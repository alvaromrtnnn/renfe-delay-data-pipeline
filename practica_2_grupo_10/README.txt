PRÁCTICA 2: TRATAMIENTO Y VISUALIZACIÓN DE DATOS - PROGRAMACIÓN PARA CIENCIA DE DATOS
Grupo 10

TEMÁTICA
El proyecto analiza la circulación ferroviaria en España (AVE, Larga y Media Distancia,
Regionales, etc.) y sus retrasos, cruzando los datos de tráfico con factores externos:
clima, obras e incidencias en la red, material rodante y recorrido de cada tren.
En la Práctica 1 se recolectaron 5 recursos mediante web scraping (horariotren.es,
radardetrenes.com, aemet.es y adif.es). En la Práctica 2 se limpian, se cruzan en una
tabla maestra y se responden 5 preguntas de análisis con tablas y gráficas.


ESTRUCTURA DEL ENTREGABLE
- README.txt          Este archivo.
- requirements.txt    Paquetes de Python necesarios y versiones mínimas.
- main.py             Punto de entrada: ejecuta todo el análisis (ver "Cómo ejecutar").

- datos/brutos/       Los 5 CSV obtenidos con el scraping (punto de partida):
    Trenes_retraso_CSV.csv        trenes en circulación, origen, destino, tipo y minutos de retraso.
    Ruta_trenes_CSV.csv           paradas de cada tren (se une por id_tren).
    Materiales_rodantes_CSV.csv   ficha técnica del tren de cada servicio.
    Clima_provincias_CSV.csv      temperatura, viento, lluvia y humedad por provincia.
    Obras_e_incidencias_CSV.csv   obras e incidencias activas y comunidades afectadas.
  Las capturas nuevas se AÑADEN a estos ficheros con las columnas id_captura y fecha_hora.

- datos/auxiliares/estaciones_provincias.csv
    Tabla creada por nosotros: nombre normalizado de cada estación y su provincia
    (con los mismos nombres de provincia que usa AEMET). Permite cruzar las rutas con
    el clima (por provincia) y con las obras (por comunidad autónoma).

- datos/limpios/      Se genera al ejecutar main.py:
    trenes_limpio.csv, material_limpio.csv, rutas_limpio.csv, clima_limpio.csv,
    obras_limpio.csv y tabla_maestra.csv (una fila por tren con toda la información).

- graficas/           Se genera al ejecutar main.py: una imagen PNG por gráfica.

- scraping/           Código de la Práctica 1 (mejorado):
    trenes_retraso_scraping.py           horariotren.es -> Trenes_retraso_CSV.csv
    material_rodante_y_ruta_scraping.py  radardetrenes.com -> Materiales_rodantes_CSV.csv y Ruta_trenes_CSV.csv
    clima_provincias_scraping.py         aemet.es -> Clima_provincias_CSV.csv
    obras_e_incidencias_scraping.py      adif.es -> Obras_e_incidencias_CSV.csv
    utilidades.py                        función guardar_csv: añade id_captura y fecha_hora
                                         y acumula las capturas en datos/brutos.
    lanzar_scraping.py                   lanza los 4 scripts seguidos con el mismo id de captura.

- analisis/           Código de la Práctica 2:
    limpieza.py        carga los CSV brutos y los limpia (tipos de datos, números con
                       separadores españoles, nombres de estación, provincias y comunidades).
    transformacion.py  une los 5 recursos en la tabla maestra.
    preguntas.py       responde a cada pregunta con tablas por pantalla y gráficas en graficas/.


CÓMO EJECUTAR
1. Instalar las dependencias (Python 3.10 o superior):
       pip install -r requirements.txt
2. Ejecutar el análisis completo (limpieza + transformación + preguntas y gráficas):
       python main.py
   Las tablas salen por pantalla y las gráficas se guardan en graficas/.
3. (Opcional) Hacer una captura nueva antes del análisis. Necesita Firefox instalado
   (Selenium usa geckodriver) y tarda varios minutos:
       python main.py --scraping
   Cada script de scraping también se puede ejecutar por separado:
       python scraping/trenes_retraso_scraping.py

DEPENDENCIAS (probado con estas versiones)
    pandas 2.2.3 y 3.0.5, numpy 2.0, matplotlib 3.9.2, selenium 4.x


TRANSFORMACIONES REALIZADAS (analisis/limpieza.py y analisis/transformacion.py)
- Los CSV se leen como texto y se convierte cada columna a mano, porque pandas leía
  la potencia "2.200" (dos mil doscientos kW) como 2.2, y los id_tren con ceros
  ("00621") perdían los ceros.
- Longitud y masa: coma decimal ("93,84" -> 93.84).
- Velocidad y plazas: se toma el primer número ("330 (AVE) / 300 (Avlo)" -> 330).
- Tensión -> nueva columna electrificacion (3 kV convencional, 25 kV alta velocidad,
  bitensión, diésel o desconocida). Fabricante principal y serie del tren.
- Nombres de estación normalizados (minúsculas, sin tildes ni guiones) para que
  coincidan los de horariotren.es y radardetrenes.com. Se pasa de un 35 % a un 84 %
  de orígenes que coinciden entre las dos webs.
- Cada estación recibe provincia y comunidad autónoma; cada obra se separa en una
  fila por comunidad afectada (explode).
- Tabla maestra (merge de los 5 recursos): para cada tren, su material, nº de
  paradas, provincias y comunidades que atraviesa, nº de obras e incidencias en esas
  comunidades, si pasa por un tramo concreto en obras (lugares del título del aviso)
  y el clima en las provincias del recorrido (lluvia y viento máximos, temperatura y
  humedad medias).


PREGUNTAS DE ANÁLISIS (analisis/preguntas.py)
P1. ¿Qué compañía y qué tipo de servicio acumulan más retraso?
    Retraso medio, mediano y % de trenes puntuales (<= 5 min) por compañía y por tipo.
    En la captura actual todos los trenes son de Renfe, así que la comparación se hace
    entre sus servicios (AVE, AVLO, Alvia, Regional...). Si en nuevas capturas aparecen
    Iryo u Ouigo, el código los separa automáticamente.
P2. ¿Influye el material rodante (electrificación, fabricante, velocidad, plazas...)?
P3. ¿Se retrasan más los trenes que pasan por zonas con obras o incidencias?
P4. ¿Hay relación entre el clima del recorrido (lluvia, viento) y el retraso?
P5. ¿A qué hora del día hay más retraso? (necesita al menos 2 capturas con fecha).


