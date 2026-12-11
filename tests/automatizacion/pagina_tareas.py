
"""Page Object de la pantalla única del Sistema de Gestión de Tareas."""
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

TARJETAS = "#lista li.task"


class PaginaTareas:
    def __init__(self, driver, url_base, segundos=8):
        self.d = driver
        self.url = url_base
        self.segundos = segundos

    # esperas
    def esperar(self, condicion, descripcion="condición esperada"):
        """Reintenta `condicion()` hasta que sea verdadera (tolera re-renderizados del listado)."""
        espera = WebDriverWait(
            self.d, self.segundos,
            ignored_exceptions=(StaleElementReferenceException, NoSuchElementException),
        )
        return espera.until(lambda _d: bool(condicion()), f"No se cumplió: {descripcion}")

    def abrir(self):
        self.d.get(self.url)
        self.esperar(lambda: self.d.find_element(By.ID, "contador").get_attribute("textContent").startswith("("),
                     "el listado terminó de cargar")

    #  formulario
    def _el(self, id_):
        return self.d.find_element(By.ID, id_)

    def valor(self, id_):
        return self._el(id_).get_attribute("value")

    def completar_formulario(self, titulo=None, descripcion=None, prioridad=None, estado=None):
        if titulo is not None:
            campo = self._el("titulo")
            campo.clear()
            campo.send_keys(titulo)
        if descripcion is not None:
            campo = self._el("descripcion")
            campo.clear()
            campo.send_keys(descripcion)
        if prioridad is not None:
            Select(self._el("prioridad")).select_by_value(prioridad)
        if estado is not None:
            Select(self._el("estado")).select_by_value(estado)

    def guardar(self):
        self._el("guardar").click()

    def registrar(self, titulo, descripcion="", prioridad=None, estado=None):
        self.completar_formulario(titulo, descripcion, prioridad, estado)
        self.guardar()
        self.esperar_mensaje("Tarea creada correctamente")
        self.esperar(lambda: titulo in self.titulos(), f"'{titulo}' aparece en el listado")

    def cancelar_edicion(self):
        self._el("cancelar").click()

    def boton_cancelar_visible(self):
        return self._el("cancelar").is_displayed()

    def titulo_formulario(self):
        return self._el("titulo-form").text

    def texto_boton_guardar(self):
        return self._el("guardar").text

    def estado_formulario(self):
        return Select(self._el("estado")).first_selected_option.get_attribute("value")

    def prioridad_formulario(self):
        return Select(self._el("prioridad")).first_selected_option.get_attribute("value")

    def error_titulo(self):
        return self._el("err-titulo").text

    def titulo_marcado_invalido(self):
        return "invalid" in self._el("titulo").get_attribute("class")

    #  mensajes
    def mensaje(self):
        toast = self._el("toast")
        return toast.text if toast.is_displayed() else ""

    def esperar_mensaje(self, contiene):
        self.esperar(lambda: contiene in self.mensaje(), f"mensaje '{contiene}'")

    def mensaje_vacio(self):
        vacio = self._el("vacio")
        return vacio.text if vacio.is_displayed() else None

    #  listado
    def tarjetas(self):
        return self.d.find_elements(By.CSS_SELECTOR, TARJETAS)

    def titulos(self):
        out = []
        for li in self.tarjetas():
            texto = li.find_element(By.CSS_SELECTOR, ".t-title").get_attribute("textContent")
            out.append(texto.split(" · ", 1)[1])
        return out

    def contador(self):
        texto = self._el("contador").get_attribute("textContent")  # "(3)"
        return int(texto.strip("() ")) if texto.strip("() ") else 0

    def tarjeta(self, titulo):
        for li in self.tarjetas():
            if li.find_element(By.CSS_SELECTOR, ".t-title").get_attribute("textContent").endswith(f" · {titulo}"):
                return li
        raise NoSuchElementException(f"No hay una tarjeta con el título '{titulo}'")

    def datos_tarjeta(self, titulo):
        li = self.tarjeta(titulo)
        encabezado = li.find_element(By.CSS_SELECTOR, ".t-title").get_attribute("textContent")
        descripciones = li.find_elements(By.CSS_SELECTOR, ".t-desc")
        insignias = li.find_elements(By.CSS_SELECTOR, ".badge")
        return {
            "id": int(encabezado.split(" · ", 1)[0].lstrip("#")),
            "titulo": titulo,
            "descripcion": descripciones[0].get_attribute("textContent") if descripciones else "",
            "prioridad": insignias[0].get_attribute("textContent"),   # "Prioridad alta"
            "estado": insignias[1].get_attribute("textContent"),      # "En progreso"
            "fecha": li.find_element(By.CSS_SELECTOR, "time").get_attribute("textContent"),
            "clases": li.get_attribute("class").split(),
        }

    def estilo_titulo(self, titulo, propiedad):
        return self.tarjeta(titulo).find_element(By.CSS_SELECTOR, ".t-title").value_of_css_property(propiedad)

    def estados_en_pantalla(self):
        return {t: self.datos_tarjeta(t)["estado"] for t in self.titulos()}

    # acciones sobre una tarjeta
    def editar(self, titulo):
        self.tarjeta(titulo).find_element(By.CSS_SELECTOR, "button.edit").click()

    def eliminar(self, titulo):
        self.tarjeta(titulo).find_element(By.CSS_SELECTOR, "button.danger").click()

    def cambiar_estado(self, titulo, valor):
        Select(self.tarjeta(titulo).find_element(By.CSS_SELECTOR, "select")).select_by_value(valor)

    #  búsqueda y filtros
    def buscar(self, texto):
        campo = self._el("buscar")
        # clear() no dispara el evento 'input'; se borra como lo haría una persona
        campo.send_keys(Keys.CONTROL, "a", Keys.BACKSPACE)
        if texto:
            campo.send_keys(texto)
            
    def filtrar_estado(self, valor):
        Select(self._el("f-estado")).select_by_value(valor)
    #  diálogo confirm()
    def texto_alerta(self):
        return WebDriverWait(self.d, 5).until(EC.alert_is_present()).text

    def aceptar_alerta(self):
        WebDriverWait(self.d, 5).until(EC.alert_is_present()).accept()

    def rechazar_alerta(self):
        WebDriverWait(self.d, 5).until(EC.alert_is_present()).dismiss()
