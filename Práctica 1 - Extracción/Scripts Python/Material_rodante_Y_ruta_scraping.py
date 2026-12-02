from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time

# Tus mismos XPaths de siempre, solo los saco arriba para que quede más limpio
XPATH_CERCANIAS = "//button[@class='rounded-xl px-2 py-1.5 text-xs font-medium tracking-wide transition-all text-muted-foreground hover:text-foreground']"
XPATH_H2 = "//h2[@class='font-display text-display font-bold leading-none tracking-[0.01em] tabular-nums text-foreground']"
XPATH_MATERIAL = "//section[@id='material']//div[@class='font-display text-title font-semibold text-foreground']"
XPATH_VALORES = "//section[@id='material']//dd[@class='mt-px text-body font-semibold tabular-nums text-foreground']"

driver = webdriver.Firefox()
driver.get("https://radardetrenes.com/")

time.sleep(5)

# Aceptamos cookies
try:
    boton_cookies = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.ID, "accept-btn"))
    )
    boton_cookies.click()
    print("Cookies aceptadas.")
except Exception:
    print("No aparece el aviso de cookies; probablemente ya están aceptadas.")

# Descartamos Cercanías
try:
    b = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, XPATH_CERCANIAS))
    )
    b.click()
except Exception as e:
    print(f"Error al descartar Cercanías: {e}")

# Obtenemos el listado de trenes
try:
    listado_trenes = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, "div[data-train-list-scroller]")
        )
    )
except Exception as e:
    print(f"Error al encontrar el listado: {e}")
    driver.quit()
    raise

datos_paradas = []
datos_materiales = []
trenes_procesados = set()
errores = []

fin_lista = False

# Recorremos el listado y procesamos los trenes
while not fin_lista:
    ids_visibles = []
    for b in listado_trenes.find_elements(By.TAG_NAME, "button"):
        try:
            ids_visibles.append(
                b.find_element(By.CSS_SELECTOR, "span.font-mono").text.strip()
            )
        except Exception:
            pass

    for id_boton in ids_visibles:
        if not id_boton or id_boton in trenes_procesados:
            continue

        try:
            # Localizamos el botón
            boton = listado_trenes.find_element(
                By.CSS_SELECTOR, f'button[aria-label*=" {id_boton},"]'
            )
            boton.click()

            WebDriverWait(driver, 3).until(
                EC.text_to_be_present_in_element((By.XPATH, XPATH_H2), id_boton)
            )
            num_id = driver.find_element(By.XPATH, XPATH_H2).text

            # Extraemos el material
            material = WebDriverWait(driver, 3).until(
                EC.visibility_of_element_located((By.XPATH, XPATH_MATERIAL))
            )
            nombre_material = material.text

            # Extraemos los valores
            valores = WebDriverWait(driver, 3).until(
                EC.visibility_of_all_elements_located((By.XPATH, XPATH_VALORES))
            )

            textos = [v.text for v in valores]

            vel_max_valor = textos[0].replace("km/h", "").strip()
            plazas = textos[1]
            fabricante = textos[2]
            potencia = textos[3].replace("kW", "").strip()

            if len(textos) == 10:
                tension = textos[4].replace("V", "").strip()
                longitud = textos[5].replace("m", "").strip()
                masa = textos[6].replace("t", "").strip()
            else:
                tension = "No especificada"
                longitud = textos[4].replace("m", "").strip()
                masa = textos[5].replace("t", "").strip()


            # Recorrido
            # lista donde estan las paradas
            lista_paradas = WebDriverWait(driver, 3).until(
                EC.visibility_of_element_located((By.XPATH, "//div[@id = 'train-route-timeline']"))
            )
            paradas = lista_paradas.find_elements(By.XPATH, "//div[contains(@class, 'line-clamp-2')]")

            nombre_paradas = [p.text.strip() for p in paradas if p.text.strip()]

            # Eliminamos la segunda y tercera posición porque son erroneas
            del nombre_paradas[1:3]

            print(nombre_paradas)

            #numero paradas
            num_paradas = len(nombre_paradas)

            # Guardamos una fila por cada parada
            for orden, parada in enumerate(nombre_paradas, start=1):
                datos_paradas.append({
                    "id_tren": num_id,
                    "orden": orden,
                    "parada": parada,
                    "es_origen": orden == 1,
                    "es_destino": orden == num_paradas,
                    "numero_paradas": num_paradas
                })


            # Almacenamos los datos del material rodante
            datos_materiales.append({
                "id_tren": num_id,
                "nombre material": nombre_material,
                "velocidad máxima": vel_max_valor,
                "plazas": plazas,
                "fabricante": fabricante,
                "potencia": potencia,
                "tension": tension,
                "longitud": longitud,
                "masa": masa,
            })

            print(f"Procesado: {num_id}")

        except Exception as e:
            print(f"Error procesando {id_boton}: {type(e).__name__}")
            errores.append(id_boton)

        finally:
            # Lo marcamos siempre: si falla no lo reintentamos en cada vuelta
            trenes_procesados.add(id_boton)

        fin_lista = driver.execute_script(
            """
            return arguments[0].scrollTop + arguments[0].clientHeight
                   >= arguments[0].scrollHeight - 2
            """,
            listado_trenes
        )

        # Si no hemos llegado al final, seguimos desplazándonos
        if not fin_lista:
            driver.execute_script(
                "arguments[0].scrollTop += 500",
                listado_trenes
            )
            time.sleep(0.2)

driver.quit()

# Guardamos los resultados:
# 1. De las paradas de los trenes
df_paradas = pd.DataFrame(datos_paradas)
df_paradas.to_csv("Ruta_trenes_CSV.csv", index=False, encoding="utf-8-sig")

# 2. Del material rodante
df_material = pd.DataFrame(datos_materiales)
df_material.to_csv("Materiales_rodantes_CSV.csv", index=False, encoding="utf-8-sig")

print("Archivo CSV guardado correctamente.")

driver.quit()



