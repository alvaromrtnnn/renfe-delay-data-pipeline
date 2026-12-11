from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd

from utilidades import guardar_csv

driver = webdriver.Firefox()
driver.get("https://www.aemet.es/es/eltiempo/observacion/ultimosdatos")

# Aquí va a ir la información de cada estación meteorológica.
datos_estaciones = []
provincias = []

#aceptar cookies
try:
    b = WebDriverWait(driver,10).until(EC.presence_of_element_located((By.XPATH, "//button[@class='boton_cookies']")))
    b.click()
except Exception as e:
    print(f"Error al aceptar las cookies: {e}")

# Seleccionar todas las filas de la tabla
try:
    filas = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable(
            (By.XPATH, "//select[@id='udat-filas-pagina-horario']")
        )
    )
    filas.click()

    todas = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable(
            (By.XPATH, "//select[@id='udat-filas-pagina-horario']/option[@value='0']")
        )
    )
    todas.click()


except Exception as e:
    print(f"Error al seleccionar todas las filas: {e}")

try:
    # Esperar a que aparezca el primer elemento
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (By.XPATH, "//span[@class='udat-cell-clamp']")
        )
    )

    # Obtener todos los elementos que tengan esa clase
    provincias_elementos = driver.find_elements(
        By.XPATH, "//span[@class='udat-cell-clamp']"
    )

    #provincias
    provincias = []

    for elemento in provincias_elementos:
        provincias.append(elemento.text.strip())

    provincias = list(set(provincias))

    print(provincias)

except Exception as e:
    print(f"Error: {e}")


def primer_valor(filas, campo, atributo=None):
    """Devuelve el primer valor no vacío ('-') de la columna 'campo' entre
    todas las estaciones de una provincia. Antes el índice 'i' se arrastraba
    de una variable a la siguiente; ahora cada variable empieza desde la
    primera estación."""
    for fila in filas:
        try:
            celda = fila.find_element(By.XPATH, f".//td[@data-field='{campo}']")
        except Exception:
            continue
        if celda.text.strip() not in ("", "-"):
            return celda.get_attribute(atributo) if atributo else celda.text
    return "NaN"


# Sacar información meteorológica de cada provincia
for provincia in provincias:
    try:
        filas = driver.find_elements(
            By.XPATH, f"//tr[.//span[normalize-space()='{provincia}']]"
        )

        estacion = {
            "provincia": provincia,
            "temperatura": primer_valor(filas, "temperatura"),
            # OJO: revisad en la web que este campo es la VELOCIDAD del viento
            # y no la dirección (por los valores, 1-28, parece velocidad en km/h)
            "viento": primer_valor(filas, "dir_viento", "data-sort-value"),
            "precipitaciones": primer_valor(filas, "precipitacion"),
            "humedad": primer_valor(filas, "humedad"),
        }
        datos_estaciones.append(estacion)
        print(estacion)

    except Exception as e:
        print(f"Error con {provincia}: {e}")


# Crear DataFrame
df = pd.DataFrame(datos_estaciones)

# Guardar CSV
guardar_csv(df, "Clima_provincias_CSV.csv")

driver.quit()
