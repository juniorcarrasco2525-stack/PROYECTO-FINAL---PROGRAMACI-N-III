"""HU-10: Filtrar tareas por estado."""
import pytest
from selenium.webdriver.support.ui import Select

pytestmark = pytest.mark.hu("HU-10")

ETIQUETA = {"pendiente": "Pendiente", "en_progreso": "En progreso", "completada": "Completada"}


@pytest.fixture
def mezcla(servidor):
    servidor.crear_tarea("P1", estado="pendiente")
    servidor.crear_tarea("P2", estado="pendiente")
    servidor.crear_tarea("E1", estado="en_progreso")
    servidor.crear_tarea("C1", estado="completada")
    servidor.crear_tarea("C2", estado="completada")


def _solo_estado(pagina, estado, cantidad):
    return pagina.contador() == cantidad and all(v == ETIQUETA[estado] for v in pagina.estados_en_pantalla().values())


def test_filtrar_solo_pendientes(pagina, mezcla, evidencia):
    """Seleccionar 'Pendiente' muestra únicamente tareas pendientes"""
    pagina.abrir()
    evidencia.capturar("Cinco tareas sin filtro")
    pagina.filtrar_estado("pendiente")
    pagina.esperar(lambda: _solo_estado(pagina, "pendiente", 2), "solo 2 tareas pendientes")
    evidencia.capturar("Filtro: Pendiente")

    assert sorted(pagina.titulos()) == ["P1", "P2"]


def test_filtrar_solo_completadas(pagina, mezcla, evidencia):
    """Seleccionar 'Completada' muestra únicamente tareas completadas"""
    pagina.abrir()
    pagina.filtrar_estado("completada")
    pagina.esperar(lambda: _solo_estado(pagina, "completada", 2), "solo 2 tareas completadas")
    evidencia.capturar("Filtro: Completada")

    assert sorted(pagina.titulos()) == ["C1", "C2"]


def test_volver_a_ver_todas_las_tareas(pagina, mezcla, evidencia):
    """Elegir 'Todos los estados' elimina el filtro y muestra todas las tareas"""
    pagina.abrir()
    pagina.filtrar_estado("completada")
    pagina.esperar(lambda: pagina.contador() == 2, "filtro aplicado")
    evidencia.capturar("Con filtro: 2 tareas")
    pagina.filtrar_estado("")
    pagina.esperar(lambda: pagina.contador() == 5, "se muestran las 5 tareas")
    evidencia.capturar("Sin filtro: 5 tareas")

    assert Select(pagina.d.find_element("id", "f-estado")).first_selected_option.text == "Todos los estados"


def test_resultados_coherentes_con_el_filtro(pagina, mezcla, servidor, evidencia):
    """El contador y los resultados coinciden con las tareas almacenadas del estado elegido"""
    pagina.abrir()
    pagina.filtrar_estado("en_progreso")
    pagina.esperar(lambda: _solo_estado(pagina, "en_progreso", 1), "solo 1 tarea en progreso")
    evidencia.capturar("Filtro: En progreso")

    esperado = [t["titulo"] for t in servidor.listar_tareas() if t["estado"] == "en_progreso"]
    assert pagina.titulos() == esperado == ["E1"]


def test_filtro_sin_resultados_muestra_mensaje(pagina, servidor, evidencia):
    """Si ninguna tarea tiene el estado elegido se informa que no hay tareas"""
    servidor.crear_tarea("Solo pendiente", estado="pendiente")
    pagina.abrir()
    pagina.filtrar_estado("completada")
    pagina.esperar(lambda: pagina.tarjetas() == [] and pagina.mensaje_vacio(), "aparece el mensaje de listado vacío")
    evidencia.capturar("Filtro 'Completada' sin resultados")

    assert pagina.mensaje_vacio() == "No hay tareas para mostrar."
