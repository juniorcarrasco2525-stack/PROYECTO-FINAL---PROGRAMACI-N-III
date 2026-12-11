"""HU-03: Consultar información de una tarea."""
import pytest
from selenium.webdriver.common.by import By

pytestmark = pytest.mark.hu("HU-03")


def test_seleccionar_tarea_muestra_titulo_descripcion_y_estado(pagina, servidor, evidencia):
    """Al seleccionar una tarea se cargan su título, descripción y estado"""
    tarea = servidor.crear_tarea("Configurar Prometheus", "Agregar reglas de alerta", estado="en_progreso", prioridad="baja")
    pagina.abrir()
    evidencia.capturar("Listado antes de seleccionar la tarea")
    pagina.editar("Configurar Prometheus")
    pagina.esperar(lambda: pagina.valor("titulo") == "Configurar Prometheus", "se cargan los datos de la tarea")
    evidencia.capturar("Detalle de la tarea seleccionada cargado en el formulario")

    assert pagina.titulo_formulario() == f"Editar tarea #{tarea['id']}"
    assert pagina.valor("descripcion") == "Agregar reglas de alerta"
    assert pagina.estado_formulario() == "en_progreso"
    assert pagina.prioridad_formulario() == "baja"


def test_informacion_corresponde_a_la_tarea_seleccionada(pagina, servidor, evidencia):
    """Con varias tareas, la información mostrada es la de la tarea elegida"""
    servidor.crear_tarea("Tarea uno", "Descripción uno", estado="pendiente")
    segunda = servidor.crear_tarea("Tarea dos", "Descripción dos", estado="completada")
    servidor.crear_tarea("Tarea tres", "Descripción tres", estado="en_progreso")
    pagina.abrir()
    pagina.editar("Tarea dos")
    pagina.esperar(lambda: pagina.valor("titulo") == "Tarea dos", "se cargan los datos de la tarea dos")
    evidencia.capturar("Se seleccionó 'Tarea dos' de un listado de tres tareas")

    assert pagina.valor("id") == str(segunda["id"])
    assert pagina.valor("descripcion") == "Descripción dos"
    assert pagina.estado_formulario() == "completada"


def test_informacion_mostrada_coincide_con_la_almacenada(pagina, servidor, evidencia):
    """Los datos del detalle coinciden con los que devuelve la API"""
    tarea = servidor.crear_tarea("Documentar la API", "Tabla de endpoints", estado="pendiente", prioridad="media")
    pagina.abrir()
    pagina.editar("Documentar la API")
    pagina.esperar(lambda: pagina.valor("titulo") != "", "se cargan los datos")
    evidencia.capturar("Detalle mostrado en pantalla")

    _, almacenada = servidor.api("GET", f"/api/tareas/{tarea['id']}")
    assert pagina.valor("titulo") == almacenada["titulo"]
    assert pagina.valor("descripcion") == almacenada["descripcion"]
    assert pagina.estado_formulario() == almacenada["estado"]


def test_cancelar_la_consulta_no_modifica_la_tarea(pagina, servidor, evidencia):
    """Salir de la consulta con 'Cancelar edición' deja la tarea intacta"""
    servidor.crear_tarea("Tarea intacta", "No debe cambiar")
    pagina.abrir()
    pagina.editar("Tarea intacta")
    pagina.esperar(lambda: pagina.boton_cancelar_visible(), "aparece el botón Cancelar edición")
    pagina.cancelar_edicion()
    pagina.esperar(lambda: pagina.titulo_formulario() == "Nueva tarea", "el formulario vuelve al modo registro")
    evidencia.capturar("Formulario de nuevo en modo 'Nueva tarea'")

    assert pagina.valor("titulo") == ""
    almacenadas = servidor.listar_tareas()
    assert almacenadas[0]["titulo"] == "Tarea intacta" and almacenadas[0]["descripcion"] == "No debe cambiar"
