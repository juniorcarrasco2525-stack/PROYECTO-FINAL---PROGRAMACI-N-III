"""HU-09: Buscar tareas por título."""
import pytest

pytestmark = pytest.mark.hu("HU-09")

TAREAS = ["Configurar el pipeline", "Escribir pruebas", "Documentar la API"]


@pytest.fixture
def con_tareas(servidor):
    for t in TAREAS:
        servidor.crear_tarea(t)


def test_buscar_muestra_las_tareas_que_coinciden(pagina, con_tareas, evidencia):
    """Escribir un término en el buscador muestra solo las tareas cuyo título coincide"""
    pagina.abrir()
    evidencia.capturar("Listado completo antes de buscar")
    pagina.buscar("pipeline")
    pagina.esperar(lambda: pagina.titulos() == ["Configurar el pipeline"], "solo queda la tarea que coincide")
    evidencia.capturar("Resultado de buscar 'pipeline'")

    assert pagina.contador() == 1


def test_mensaje_cuando_no_hay_coincidencias(pagina, con_tareas, evidencia):
    """Si nada coincide se muestra un mensaje informativo"""
    pagina.abrir()
    pagina.buscar("xyz-inexistente")
    pagina.esperar(lambda: pagina.tarjetas() == [] and pagina.mensaje_vacio(), "aparece el mensaje de sin resultados")
    evidencia.capturar("Búsqueda sin coincidencias")

    assert pagina.mensaje_vacio() == "No se encontraron tareas que coincidan con la búsqueda."


def test_resultados_se_actualizan_con_cada_busqueda(pagina, con_tareas, evidencia):
    """Los resultados cambian al modificar el término y se restauran al borrarlo"""
    pagina.abrir()
    pagina.buscar("Escribir")
    pagina.esperar(lambda: pagina.titulos() == ["Escribir pruebas"], "resultados de 'Escribir'")
    evidencia.capturar("Búsqueda: 'Escribir'")

    pagina.buscar("Documentar")
    pagina.esperar(lambda: pagina.titulos() == ["Documentar la API"], "resultados de 'Documentar'")
    evidencia.capturar("Búsqueda cambiada a 'Documentar'")

    pagina.buscar("")
    pagina.esperar(lambda: sorted(pagina.titulos()) == sorted(TAREAS), "se vuelven a mostrar todas")
    evidencia.capturar("Buscador vacío: se muestran todas las tareas")
    assert pagina.mensaje_vacio() is None


def test_busqueda_parcial_sin_distinguir_mayusculas(pagina, con_tareas, evidencia):
    """La búsqueda acepta coincidencias parciales y no distingue mayúsculas de minúsculas"""
    pagina.abrir()
    pagina.buscar("PRUEBAS")
    pagina.esperar(lambda: pagina.titulos() == ["Escribir pruebas"], "coincide 'PRUEBAS' con 'pruebas'")
    evidencia.capturar("Búsqueda en mayúsculas: 'PRUEBAS'")

    pagina.buscar("ocument")
    pagina.esperar(lambda: pagina.titulos() == ["Documentar la API"], "coincidencia parcial 'ocument'")
    evidencia.capturar("Búsqueda parcial: 'ocument'")
