from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time

from utilidades import guardar_csv

# XPaths que usamos varias veces
XPATH_CERCANIAS = "//button[@class='rounded-xl px-2 py-1.5 text-xs font-medium tracking-wide transition-all text-muted-foreground hover:text-foreground']"
XPATH_H2 = "//h2[@class='font-display text-display font-bold leading-none tracking-[0.01em] tabular-nums text-foreground']"
XPATH_MATERIAL = "//section[@id='material']//div[@class='font-display text-title font-semibold text-foreground']"
XPATH_VALORES = "//section[@id='material']//dd[@class='mt-px text-body font-semibold tabular-nums text-foreground']"

driver = webdriver.Firefox()
driver.maximize_window()  # con la ventana grande el panel tapa menos el listado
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
vueltas_sin_novedad = 0  # para no quedarnos en un bucle infinito


def click_js(elemento):
    """Centra el elemento en pantalla y lo pulsa con JavaScript.
    Así funciona aunque el panel del tren tape parte del listado
    (era la causa del ElementNotInteractableException)."""
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();",
        elemento
    )


# Recorremos el listado y procesamos los trenes
while not fin_lista:
    ids_visibles = []
    for b in listado_trenes.find_elements(By.TAG_NAME, "button"):
        try:
            # textContent es más rápido y no falla si el botón está tapado
            ids_visibles.append(
                b.find_element(By.CSS_SELECTOR, "span.font-mono")
                 .get_attribute("textContent").strip()
            )
        except Exception:
            pass

    nuevos = [i for i in ids_visibles if i and i not in trenes_procesados]

    for id_boton in nuevos:
        try:
            # Localizamos el botón
            boton = listado_trenes.find_element(
                By.CSS_SELECTOR, f'button[aria-label*=" {id_boton},"]'
            )
            click_js(boton)

            WebDriverWait(driver, 5).until(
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

            # NUEVO: en la P1 vimos que muchas rutas salen incompletas (el
            # origen y luego solo las últimas paradas). Probablemente la web
            # agrupa las paradas intermedias tras un botón tipo "Ver N paradas".
            # Intentamos pulsarlo. NO lo hemos podido comprobar en la web:
            # revisad el texto exacto del botón y ajustad el XPath si hace falta.
            expandida = False
            try:
                boton_paradas = lista_paradas.find_element(
                    By.XPATH, ".//button[contains(., 'parada') or contains(., 'Ver') or contains(., 'Mostrar')]"
                )
                driver.execute_script("arguments[0].click();", boton_paradas)
                time.sleep(0.5)
                expandida = True
            except Exception:
                pass

            paradas = lista_paradas.find_elements(By.XPATH, "//div[contains(@class, 'line-clamp-2')]")

            nombre_paradas = [p.text.strip() for p in paradas if p.text.strip()]

            # Eliminamos la segunda y tercera posición porque no son paradas.
            # Si el botón de expandir ha funcionado, comprobad con el print de
            # abajo que estas dos posiciones siguen siendo las erróneas.
            del nombre_paradas[1:3]
            if expandida:
                print("   (lista de paradas expandida)")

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

    # ANTES este bloque estaba dentro del for: si todos los trenes visibles
    # ya estaban procesados, nunca se hacía scroll y el while no acababa
    # (por eso el script se quedaba colgado). Ahora se hace en cada vuelta.
    if nuevos:
        vueltas_sin_novedad = 0
    else:
        vueltas_sin_novedad += 1

    llegado_al_final = driver.execute_script(
        """
        return arguments[0].scrollTop + arguments[0].clientHeight
               >= arguments[0].scrollHeight - 2
        """,
        listado_trenes
    )

    # Paramos si estamos al final del listado o si llevamos 5 vueltas sin
    # encontrar trenes nuevos
    if llegado_al_final or vueltas_sin_novedad >= 5:
        fin_lista = True
    else:
        driver.execute_script("arguments[0].scrollTop += 500", listado_trenes)
        time.sleep(0.5)

print(f"Trenes procesados: {len(trenes_procesados) - len(errores)} | con error: {len(errores)}")

driver.quit()

# Guardamos los resultados (se añaden a los CSV con id_captura y fecha_hora):
# 1. De las paradas de los trenes
df_paradas = pd.DataFrame(datos_paradas)
guardar_csv(df_paradas, "Ruta_trenes_CSV.csv")

# 2. Del material rodante
df_material = pd.DataFrame(datos_materiales)
guardar_csv(df_material, "Materiales_rodantes_CSV.csv")
