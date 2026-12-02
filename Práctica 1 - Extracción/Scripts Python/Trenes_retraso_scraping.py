from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd

driver = webdriver.Firefox()
driver.get("https://horariotren.es/")

# Aquí va a ir la información de cada tren.
datos_trenes = []

# Aceptar las cookies
try:
    b = WebDriverWait(driver,10).until(EC.presence_of_element_located((By.XPATH, "//button[@data-testid='cookie-accept']")))
    b.click()
except Exception as e:
    print(f"Error al aceptar las cookies: {e}")


# Irse al mapa
button = WebDriverWait(driver,10).until(EC.presence_of_element_located((By.XPATH, "//a[@data-testid='hero-cta-map']")))
button.click()


# Listado trenes cirulando
try:
    listado_trenes = WebDriverWait(driver,10).until(EC.presence_of_element_located((By.XPATH,"//ul[@data-testid='running-list']")))
    WebDriverWait(driver, 20).until(
        lambda d: len(
            listado_trenes.find_elements(By.XPATH, ".//button")
        ) > 0
    )
    trenes = listado_trenes.find_elements(By.XPATH, ".//button")
except Exception as e:
    print(f"Error: {e}")

# Sacar info de cada tren
for i in range(len(trenes)):
    try:
        trenes_actualizados = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located(
                (By.XPATH, "//ul[@data-testid='running-list']//button")
            )
        )

        tren = trenes_actualizados[i]
        tren.click()

        identificador = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, "//span[@class='font-mono']")
            )
        )
        num_id = identificador.text

        tipo = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, "//a[@data-testid='panel-train-link']")
            )
        )
        tipo_tren = tipo.text.split("·")[0].strip()

        try:
            retraso = WebDriverWait(driver, 3).until(
                EC.visibility_of_element_located(
                    (By.XPATH, "//span[contains(@class, 'tnum') and contains(@class, 'text-xs')]")
                )
            )
            num_retraso = retraso.text

        except:
            num_retraso = "NaN"

        origen_destino = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located(
                (By.XPATH, "//a[@class='block truncate text-xs text-muted-foreground hover:text-link hover:underline']")
            )
        )

        texto = origen_destino.text
        estaciones = texto.split("→")
        origen = estaciones[0].strip()
        destino = estaciones[-1].strip()

        # Almacenamos datos
        tren = {
            "id_tren": num_id,
            "origen": origen,
            "destino": destino,
            "tipo": tipo_tren,
            "retraso": num_retraso
        }
        datos_trenes.append(tren)

        cerrar = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[@aria-label='Cerrar']")
            )
        )
        cerrar.click()
    except Exception as e:
        print(f"Error en el tren {i + 1}: {e}")

for tren in datos_trenes:
    if tren["retraso"] == "Puntual" or tren["retraso"] == "—":
        tren["retraso"] = 0
    else:
        tren["retraso"] = int(tren["retraso"].replace("+", "").replace(" min", ""))


df = pd.DataFrame(datos_trenes)

df.to_csv("Trenes_retraso_CSV.csv", index=False, encoding="utf-8-sig")

print("Archivo CSV guardado correctamente.")
driver.quit()