PRÁCTICA 1: RECOLECCIÓN DE DATOS - PROGRAMACIÓN PARA CIENCIA DE DATOS

El proyecto analiza en tiempo real la circulación ferroviaria en España (AVE, Larga y Media Distancia, Regionales, etc.) y sus retrasos. Es un tema actual y recurrente que permite cruzar los datos de tráfico con factores externos para investigar en la Práctica 2 qué hay detrás de cada retraso (climatología, obras, incidencias en la vía, tipo de tren o rutas).

Dado que los datos se obtienen en vivo, los 5 ficheros CSV adjuntos corresponden a una ejecución concreta y sirven como muestra de la estructura generada. De cara a la Práctica 2 se realizarán nuevas capturas para ampliar el volumen de datos e intentar así mostrar los resultados más acordes a la actualidad.

RECURSOS RECOLECTADOS
- Trenes_retraso_CSV.csv: trenes en circulación en el momento de la captura, origen, destino, tipo de servicio y minutos de retraso.
- Ruta_trenes_CSV.csv: secuencia de paradas y orden de paso de cada tren (vinculable mediante id_tren).
- Obras_e_incidencias_CSV.csv: avisos activos de obras e incidencias en la red ferroviaria, atendiendo a las ciudades afectadas.
- Materiales_rodantes_CSV.csv: ficha técnica del modelo de tren asignado a cada servicio (velocidad máxima, plazas, potencia, etc.).
- Clima_provincias_CSV.csv: temperatura, viento, precipitaciones y humedad por provincia en el instante de la extracción.

El fichero .zip se estructura de la siguiente manera:
- README.txt (archivo actual).
- CSVs/: Carpeta con los 5 ficheros tabulares de recursos recolectados mencionados.
- Scripts Python/: Carpeta con el código fuente en Python empleado para la extracción automatizada y generación de los CSVs (4 scripts en total para la extracción de los 5 recursos).

