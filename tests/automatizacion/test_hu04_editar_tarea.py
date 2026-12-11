"""HU-04: Editar una tarea."""
import pytest

pytestmark = pytest.mark.hu("HU-04")


def test_editar_titulo_y_descripcion(pagina, servidor, evidencia):
    """Modificar título y descripción guarda los cambios y actualiza el listado"""
    servidor.crear_tarea("Titulo viejo", "Descripción vieja")
    pagina.abrir()
    pagina.editar("Titulo viejo")
    pagina.esperar(lambda: pagina.valor("titulo") == "Titulo viejo", "se carga la tarea en el formulario")
    pagina.completar_formulario(titulo="Título corregido", descripcion="Descripción corregida")
    evidencia.capturar("Formulario de edición con los nuevos datos")
    pagina.guardar()
    pagina.esperar_mensaje("Tarea actualizada correctamente")
    pagina.esperar(lambda: pagina.titulos() == ["Título corregido"], "el listado muestra el título nuevo")
    evidencia.capturar("Listado con la información actualizada")

    assert pagina.datos_tarjeta("Título corregido")["descripcion"] == "Descripción corregida"
    assert pagina.titulo_formulario() == "Nueva tarea"  # el formulario vuelve al modo registro


def test_editar_prioridad_y_estado(pagina, servidor, evidencia):
    """Se pueden modificar también la prioridad y el estado"""
    servidor.crear_tarea("Tarea a reclasificar", prioridad="baja", estado="pendiente")
    pagina.abrir()
    pagina.editar("Tarea a reclasificar")
    pagina.esperar(lambda: pagina.valor("titulo") != "", "se carga la tarea")
    pagina.completar_formulario(prioridad="alta", estado="completada")
    pagina.guardar()
    pagina.esperar_mensaje("Tarea actualizada correctamente")
    pagina.esperar(lambda: pagina.datos_tarjeta("Tarea a reclasificar")["estado"] == "Completada", "se refleja el estado")
    evidencia.capturar("Tarea con prioridad alta y estado completada")

    datos = pagina.datos_tarjeta("Tarea a reclasificar")
    assert datos["prioridad"] == "Prioridad alta"
    almacenada = servidor.listar_tareas()[0]
    assert (almacenada["prioridad"], almacenada["estado"]) == ("alta", "completada")


def test_titulo_obligatorio_al_editar(pagina, servidor, evidencia):
    """Al editar no se permite dejar el título vacío y la tarea no cambia"""
    servidor.crear_tarea("Tarea protegida", "Contenido original")
    pagina.abrir()
    pagina.editar("Tarea protegida")
    pagina.esperar(lambda: pagina.valor("titulo") == "Tarea protegida", "se carga la tarea")
    pagina.completar_formulario(titulo="")
    pagina.guardar()
    pagina.esperar(lambda: pagina.error_titulo() != "", "aparece el error de validación")
    evidencia.capturar("Edición rechazada: 'El título es obligatorio'")

    assert pagina.error_titulo() == "El título es obligatorio"
    almacenada = servidor.listar_tareas()[0]
    assert almacenada["titulo"] == "Tarea protegida" and almacenada["descripcion"] == "Contenido original"


def test_cambios_persisten_tras_recargar_la_pagina(pagina, servidor, evidencia):
    """Los cambios guardados siguen presentes después de recargar"""
    servidor.crear_tarea("Antes de editar")
    pagina.abrir()
    pagina.editar("Antes de editar")
    pagina.esperar(lambda: pagina.valor("titulo") == "Antes de editar", "se carga la tarea")
    pagina.completar_formulario(titulo="Después de editar")
    pagina.guardar()
    pagina.esperar_mensaje("Tarea actualizada correctamente")
    pagina.abrir()  # recarga completa
    evidencia.capturar("Tras recargar la página se conserva el título editado")

    assert pagina.titulos() == ["Después de editar"]


def test_editar_no_crea_tareas_duplicadas(pagina, servidor, evidencia):
    """Editar actualiza la misma tarea (mismo id) sin duplicarla"""
    original = servidor.crear_tarea("Tarea única")
    servidor.crear_tarea("Otra tarea")
    pagina.abrir()
    pagina.editar("Tarea única")
    pagina.esperar(lambda: pagina.valor("titulo") == "Tarea única", "se carga la tarea")
    pagina.completar_formulario(titulo="Tarea única editada")
    pagina.guardar()
    pagina.esperar(lambda: "Tarea única editada" in pagina.titulos(), "el listado muestra el cambio")
    evidencia.capturar("Listado con la misma cantidad de tareas")

    assert pagina.contador() == 2
    assert pagina.datos_tarjeta("Tarea única editada")["id"] == original["id"]
    assert len(servidor.listar_tareas()) == 2
