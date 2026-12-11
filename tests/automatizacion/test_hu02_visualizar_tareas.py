"""HU-02: Visualizar tareas registradas."""
import pytest

pytestmark = pytest.mark.hu("HU-02")


def test_mensaje_cuando_no_existen_tareas(pagina, evidencia):
    """Sin tareas se muestra el mensaje 'No hay tareas para mostrar.'"""
    pagina.abrir()
    evidencia.capturar("Listado vacío con su mensaje informativo")

    assert pagina.mensaje_vacio() == "No hay tareas para mostrar."
    assert pagina.tarjetas() == []
    assert pagina.contador() == 0


def test_muestra_todas_las_tareas_almacenadas(pagina, servidor, evidencia):
    """El listado muestra todas las tareas almacenadas"""
    for titulo in ["Diseñar la base de datos", "Escribir pruebas", "Publicar la imagen Docker"]:
        servidor.crear_tarea(titulo)
    pagina.abrir()
    evidencia.capturar("Listado con las 3 tareas almacenadas")

    assert sorted(pagina.titulos()) == sorted(["Diseñar la base de datos", "Escribir pruebas", "Publicar la imagen Docker"])
    assert pagina.contador() == 3
    assert pagina.mensaje_vacio() is None


def test_muestra_informacion_principal_de_cada_tarea(pagina, servidor, evidencia):
    """Cada tarea muestra título, descripción, prioridad, estado y fecha de creación"""
    servidor.crear_tarea("Preparar la demo", "Grabar el video del incremento", estado="en_progreso", prioridad="alta")
    pagina.abrir()
    evidencia.capturar("Tarjeta con la información principal de la tarea")

    datos = pagina.datos_tarjeta("Preparar la demo")
    assert datos["descripcion"] == "Grabar el video del incremento"
    assert datos["prioridad"] == "Prioridad alta"
    assert datos["estado"] == "En progreso"
    assert datos["fecha"].startswith("Creada:")


def test_listado_se_actualiza_al_registrar_una_tarea(pagina, servidor, evidencia):
    """El listado se actualiza (y el mensaje vacío desaparece) al registrar una tarea nueva"""
    pagina.abrir()
    assert pagina.mensaje_vacio() == "No hay tareas para mostrar."
    pagina.registrar("Primera tarea")
    evidencia.capturar("Tras registrar la primera tarea desaparece el mensaje de listado vacío")
    assert pagina.mensaje_vacio() is None and pagina.contador() == 1

    pagina.registrar("Segunda tarea")
    evidencia.capturar("Listado actualizado con la segunda tarea (la más reciente primero)")
    assert pagina.titulos() == ["Segunda tarea", "Primera tarea"]
    assert pagina.contador() == 2
