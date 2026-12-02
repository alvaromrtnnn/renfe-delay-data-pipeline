from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import os
import time

driver = webdriver.Firefox()
driver.get("https://www.adif.es/viajeros/estado-de-la-red")

# Aquí va a ir la información de cada incidencia y obra.
datos_red = []
contador = 1

# 1. Aceptar las cookies
try:
    b = WebDriverWait(driver, 8).until(
        EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(., 'Aceptar') or contains(., 'ACEPTAR') or contains(., 'Permitir') or contains(@id, 'cookie') or contains(@class, 'cookie')] | //a[contains(., 'Aceptar') or contains(., 'ACEPTAR')]")
        )
    )
    driver.execute_script("arguments[0].click();", b)
    time.sleep(1)
except Exception as e:
    print("Aviso cookies: continuando sin banner o ya aceptado.")


# 2. Sacar info de las INCIDENCIAS (primera pantalla: estado-de-la-red)
XPATH_INCIDENCIAS = (
    "//div[contains(@class, 'card') and (.//div[contains(@class, 'card-header')] or .//*[contains(@class, 'header')])]"
    " | //article[.//header or .//*[contains(@class, 'header')]]"
    " | //a[contains(@class, 'aviso-card')]"
)

try:
    WebDriverWait(driver, 15).until(
        lambda d: len(d.find_elements(By.XPATH, XPATH_INCIDENCIAS)) > 0
    )
    time.sleep(2)

    tarjetas_incidencias = driver.find_elements(By.XPATH, XPATH_INCIDENCIAS)

    for tarjeta in tarjetas_incidencias:
        try:
            texto_completo = tarjeta.text.strip()
            if not texto_completo:
                texto_completo = tarjeta.get_attribute("innerText").strip()

            lineas = [linea.strip() for linea in texto_completo.split("\n") if linea.strip()]

            if len(lineas) >= 2:
                ciudad = lineas[0]
                titulo = next((l for l in lineas[1:] if l != ciudad), lineas[1])

                incidencia = {
                    "numero": contador,
                    "ciudad": ciudad,
                    "tipo": "Incidencia",
                    "titulo": titulo
                }
                datos_red.append(incidencia)
                print(incidencia)
                contador += 1

        except Exception as e:
            print(f"Error en una tarjeta de incidencia: {e}")

except Exception as e:
    print(f"Error al obtener el listado de incidencias: {e}")


# 3. Pulsar el botón para ir a la pantalla de obras (https://www.adif.es/viajeros/avisos)
try:
    boton_obras = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (By.XPATH, "//a[contains(@href, '/viajeros/avisos') or contains(., 'avisos y obras')] | //button[contains(., 'avisos y obras')]")
        )
    )
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton_obras)
    time.sleep(1)
    driver.execute_script("arguments[0].click();", boton_obras)
    time.sleep(3)

    # Si se abrió en una nueva pestaña, cambiamos a ella
    if len(driver.window_handles) > 1:
        driver.switch_to.window(driver.window_handles[-1])

    # Aseguramos que estamos en https://www.adif.es/viajeros/avisos si el clic fue bloqueado
    if "/viajeros/avisos" not in driver.current_url:
        driver.get("https://www.adif.es/viajeros/avisos")

except Exception as e:
    print(f"Redirigiendo a avisos tras error al clicar el botón: {e}")
    driver.get("https://www.adif.es/viajeros/avisos")


# 4. Sacar info de las OBRAS (segunda pantalla: https://www.adif.es/viajeros/avisos)
# Usando las clases exactas del HTML proporcionado: a.aviso-card, div.aviso-card__header y div.aviso-card__fecha > strong
try:
    tarjetas_obras = WebDriverWait(driver, 15).until(
        EC.presence_of_all_elements_located(
            (By.XPATH, "//div[contains(@class, 'avisos-grid')]//a[contains(@class, 'aviso-card')] | //a[contains(@class, 'aviso-card')]")
        )
    )
    time.sleep(2)

    for tarjeta in tarjetas_obras:
        try:
            # Extraemos la ciudad/comunidades de <div class="aviso-card__header">
            header_elem = tarjeta.find_element(By.XPATH, ".//div[contains(@class, 'aviso-card__header')]")
            ciudad_raw = header_elem.text.strip() or header_elem.get_attribute("textContent").strip()
            # Limpiamos saltos de línea y espacios múltiples (ej. "Aragón - \n Castilla y León" -> "Aragón - Castilla y León")
            ciudad = " ".join(ciudad_raw.split())

            # Extraemos el título de la obra de <div class="aviso-card__fecha"><strong>...</strong></div>
            titulo_elem = tarjeta.find_element(By.XPATH, ".//div[contains(@class, 'aviso-card__fecha')]//strong | .//div[contains(@class, 'aviso-card__fecha')]")
            titulo_raw = titulo_elem.text.strip() or titulo_elem.get_attribute("textContent").strip()
            titulo = " ".join(titulo_raw.split())

            if ciudad and titulo:
                obra = {
                    "numero": contador,
                    "ciudad": ciudad,
                    "tipo": "Obra",
                    "titulo": titulo
                }
                datos_red.append(obra)
                print(obra)
                contador += 1

        except Exception as e:
            print(f"Error en una tarjeta de obra: {e}")

except Exception as e:
    print(f"Error al obtener el listado de obras: {e}")


# 5. Crear DataFrame y guardar CSV
df = pd.DataFrame(datos_red)
df.to_csv("Obras_e_incidencias_CSV.csv", index=False, encoding="utf-8-sig")

print("Archivo CSV guardado correctamente.")

driver.quit()