from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import random
import time


FORM_URL = input ("Ingresa la URL completa del formulario a contestar, ej: 'https://forms.eht/wqden7chd800de' ---> ").strip()

#FORM_URL         = "https://forms.gle/9bbecZtLixEYkFTr6"  #FORMULARIO PARA TESTEO!!!!!!
#------------------------------------------------------------------------------------------------------------------------------------
while True:
    try:
        TOTAL_RESPUESTAS = int (input ("Ingresa el total de respuestas a registrar: ").strip()) # editar cantidad de respuestas
        if TOTAL_RESPUESTAS > 0:
            break
        print ("Ingresa un numero mayor a 0!")  
    except ValueError:
        print ("!!!Ingresa solo numeros!!!")
#------------------------------------------------------------------------------------------------------------------------------------
#RESPUESTAS_TEXTO = [                       #LISTA DE COMENTARIOS USADOS PARA EL TESTEO!!!!
#   "Me gustaria ver tienda en linea",
#   "Todo me agrada",
#   "Me parece un muy buen proyecto",
#   "Todo me gusto",
#   "-",
#   "Me gustaria adquirir un producto suyo",
#   "Sin dudas les compraria",
#   "El que me paso el formualario esta bien guapo",
#   "Quiero un juguete ya",
#   "Sin comentarios",
#]

RESPUESTAS_TEXTO = []
print ("Ingresa tus respuestas de texto (esciribe 'listo' cuando termines): ")
print ("Usa un minimo de 6 respuestas de texto recomendado para mayor creedibilidad!")
print ("Si el formulario no tiene preguntas abiertas escribe directamente 'salir'. ")

while True:
    respuesta = input ("   Respuesta: ").strip()
    if respuesta.lower () == "listo":
        if len(RESPUESTAS_TEXTO) == 0:
            print ("Ingresa al menos una respuesta!")
        else:
            break
    elif respuesta.lower() == "salir":
        RESPUESTAS_TEXTO.append ("N/A")
        break
    elif respuesta:
        RESPUESTAS_TEXTO.append(respuesta)
        print (f" +Agregada(s) ({len(RESPUESTAS_TEXTO)} en total)")
    else:
        print ("!!! No puedes agregar una respuesta vacia")

def crear_driver():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1280,900")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=opts
    )
    driver.implicitly_wait(5)
    return driver


def manejar_pagina(driver):
    # ── 1. OPCIÓN MÚLTIPLE NORMAL (radio sueltos) ──────────────
    for grupo in driver.find_elements(By.CSS_SELECTOR, "[role='radiogroup']"):
        # Saltar si es parte de un grid (lo maneja la sección 2)
        if grupo.get_attribute("data-params"):
            continue
        opciones = grupo.find_elements(By.CSS_SELECTOR, "[role='radio']")
        if opciones:
            driver.execute_script("arguments[0].click();", random.choice(opciones))

    # ── 2. GRID DE OPCIÓN ÚNICA (filas con radios circulares) ──
    # Cada fila del grid es un radiogroup independiente dentro de una tabla
    grids = driver.find_elements(By.CSS_SELECTOR, "div[role='group'] [role='radiogroup']")
    for fila in grids:
        opciones = fila.find_elements(By.CSS_SELECTOR, "[role='radio']")
        if opciones:
            driver.execute_script("arguments[0].click();", random.choice(opciones))

    # Método alternativo por si el anterior no alcanza todas las filas
    tablas = driver.find_elements(By.CSS_SELECTOR, "table[role='group']")
    for tabla in tablas:
        filas = tabla.find_elements(By.CSS_SELECTOR, "tr")
        for fila in filas:
            celdas = fila.find_elements(By.CSS_SELECTOR, "[role='radio']")
            if celdas:
                driver.execute_script("arguments[0].click();", random.choice(celdas))

    # ── 3. CHECKBOXES (selección múltiple) ─────────────────────
    checks = driver.find_elements(By.CSS_SELECTOR, "[data-answer-value]")
    if checks:
        n = random.randint(1, len(checks))
        for opcion in random.sample(checks, n):
            driver.execute_script("arguments[0].click();", opcion)

# ── 4. TEXTO LIBRE (excluyendo el campo "Otro:" de radios/checkboxes) ──
    for campo in driver.find_elements(
        By.CSS_SELECTOR, "input[type='text']:not([aria-hidden='true'])"
    ):
        try:
            # Buscar el label/texto cercano al input para detectar "Otro:"
            padre = campo.find_element(By.XPATH, "./ancestor::*[contains(@class,'Od2TWd') or contains(@class,'jWNAHb') or contains(@class,'nWQGrd')][1]")
            texto_padre = padre.text.lower()
            palabras_ignorar = ("otro", "otros", "other", "others", "otra", "otras")
            if any(p in texto_padre for p in palabras_ignorar):
                continue
            campo.clear()
            campo.send_keys(random.choice(RESPUESTAS_TEXTO))
        except Exception:
            try:
                # Fallback: revisar el texto del elemento contenedor más cercano
                contenedor = campo.find_element(By.XPATH, "./parent::*/parent::*")
                texto_contenedor = contenedor.text.lower()
                palabras_ignorar = ("otro", "otros", "other", "others", "otra", "otras")
                if any(p in texto_contenedor for p in palabras_ignorar):
                    continue
                campo.clear()
                campo.send_keys(random.choice(RESPUESTAS_TEXTO))
            except Exception:
                pass

    # Textareas (preguntas abiertas largas) — estas sí se contestan siempre
    for campo in driver.find_elements(By.CSS_SELECTOR, "textarea"):
        try:
            campo.clear()
            campo.send_keys(random.choice(RESPUESTAS_TEXTO))
        except Exception:
            pass

    # Textareas (preguntas abiertas largas) — estas sí se contestan siempre
    for campo in driver.find_elements(By.CSS_SELECTOR, "textarea"):
        try:
            campo.clear()
            campo.send_keys(random.choice(RESPUESTAS_TEXTO))
        except Exception:
            pass

    # ── 5. DROPDOWN ────────────────────────────────────────────
    for dd in driver.find_elements(By.CSS_SELECTOR, "[role='listbox']"):
        try:
            dd.click()
            time.sleep(0.3)
            items = [i for i in driver.find_elements(
                By.CSS_SELECTOR, "[role='option']") if i.is_displayed()]
            if items:
                driver.execute_script("arguments[0].click();", random.choice(items))
        except Exception:
            pass


def detectar_accion(driver):
    """
    Detecta qué botón está disponible en la página actual.
    Devuelve: 'enviar', 'siguiente', o None
    """
    botones = driver.find_elements(By.CSS_SELECTOR, "[role='button']")
    for btn in botones:
        texto = btn.text.strip().lower()
        if texto in ("enviar", "submit"):
            return "enviar", btn
        if texto in ("siguiente", "next"):
            return "siguiente", btn
    try:
        btn = driver.find_element(By.CSS_SELECTOR, "[jsname='M2UYVd']")
        return "enviar", btn
    except Exception:
        pass
    return None, None


def responder_una_vez(driver):
    wait = WebDriverWait(driver, 8)
    driver.get(FORM_URL)
    time.sleep(1.5)

    pagina = 1
    for _ in range(20):  # máximo 20 páginas por seguridad
        print(f"        Página {pagina}...", end=" ")
        manejar_pagina(driver)
        time.sleep(0.4)

        accion, boton = detectar_accion(driver)

        if accion == "enviar":
            driver.execute_script("arguments[0].click();", boton)
            time.sleep(0.8)
            print("enviado :D")
            return True

        elif accion == "siguiente":
            driver.execute_script("arguments[0].click();", boton)
            time.sleep(1)
            print("avanzando ->")
            pagina += 1

        else:
            print("! sin botón")
            break

    return False


def main():
    print(f"Iniciando — {TOTAL_RESPUESTAS} respuestas | headless=True\n")
    driver = crear_driver()
    exitosas = fallidas = 0

    for i in range(1, TOTAL_RESPUESTAS + 1):
        print(f"  [{i:>3}/{TOTAL_RESPUESTAS}]")
        try:
            if responder_una_vez(driver):
                exitosas += 1
                print(f"         + Total ok: {exitosas}")
            else:
                fallidas += 1
                print(f"         !  No confirmado")
        except Exception as e:
            fallidas += 1
            print(f"         x Error: {e}")

    driver.quit()
    print(f"\n{'─'*40}")
    print(f"+ Exitosas: {exitosas}  x Fallidas: {fallidas}")
    print(f"{'─'*40}")


if __name__ == "__main__":
    main()
