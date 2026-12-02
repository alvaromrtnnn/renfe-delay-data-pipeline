from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd

driver = webdriver.Firefox()
driver.get("https://www.aemet.es/es/eltiempo/observacion/ultimosdatos")

# Aquí va a ir la información de cada estación meteorológica.
datos_estaciones = []

#aceptar cookies
try:
    b = WebDriverWait(driver,10).until(EC.presence_of_element_located((By.XPATH, "//button[@class='boton_cookies']")))
    b.click()
except Exception as e:
    print(f"Error al aceptar las cookies: {e}")

#seleccionar todas las filas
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


# Sacar información meteorológica de cada provincia
for provincia in provincias:

    try:
        filas = driver.find_elements(
            By.XPATH, f"//tr[.//span[normalize-space()='{provincia}']]"
        )

        i=0

        # Temperatura
        try:
            while filas[i].find_element(
                By.XPATH, ".//td[@data-field='temperatura']"
            ).text == "-":
                i+=1
            temperatura = filas[i].find_element(
                By.XPATH, ".//td[@data-field='temperatura']"
            ).text

        except:
            temperatura = "NaN"

        # Precipitaciones
        try:
            while filas[i].find_element(
                By.XPATH, ".//td[@data-field='precipitacion']"
            ).text == "-":
                i+=1
            precipitaciones = filas[i].find_element(
                By.XPATH, ".//td[@data-field='precipitacion']"
            ).text

        except:
            precipitaciones = "NaN"

        # Humedad
        try:
            while filas[i].find_element(
                By.XPATH, ".//td[@data-field='humedad']"
            ).text == "-":
                i+=1
            humedad = filas[i].find_element(
                By.XPATH, ".//td[@data-field='humedad']"
            ).text

        except:
            humedad = "NaN"

        # Viento
        try:
            while filas[i].find_element(
                By.XPATH, ".//td[@data-field='dir_viento']"
            ).text == "-":
                i+=1
            viento = filas[i].find_element(
                By.XPATH, ".//td[@data-field='dir_viento']"
            ).get_attribute("data-sort-value")

        except:
            viento = "NaN"

        estacion = {
            "provincia": provincia,
            "temperatura": temperatura,
            "viento": viento,
            "precipitaciones": precipitaciones,
            "humedad": humedad
        }

        datos_estaciones.append(estacion)

        print(estacion)

    except Exception as e:
        print(f"Error con {provincia}: {e}")


# Crear DataFrame
df = pd.DataFrame(datos_estaciones)

# Guardar CSV
df.to_csv("Clima_provincias_CSV.csv", index=False, encoding="utf-8-sig")

print("Archivo CSV guardado correctamente.")

driver.quit()
