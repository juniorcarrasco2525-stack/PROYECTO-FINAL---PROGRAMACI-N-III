"""HU-06: Actualizar el estado de una tarea."""
import pytest

pytestmark = pytest.mark.hu("HU-06")


def test_marcar_tarea_como_completada(pagina, servidor, evidencia):
    """Cambiar el estado a 'Completada' lo guarda y lo refleja en la interfaz"""
    servidor.crear_tarea("Entregar el informe")
    pagina.abrir()
    evidencia.capturar("Tarea en estado Pendiente")
    pagina.cambiar_estado("Entregar el informe", "completada")
    pagina.esperar_mensaje('Estado actualizado a "Completada"')
    pagina.esperar(lambda: pagina.datos_tarjeta("Entregar el informe")["estado"] == "Completada", "la tarjeta muestra Completada")
    evidencia.capturar("Tarea en estado Completada y mensaje de confirmación")

    assert servidor.listar_tareas()[0]["estado"] == "completada"


def test_recorrer_todos_los_estados(pagina, servidor, evidencia):
    """El estado puede pasar por Pendiente, En progreso, Completada y volver a Pendiente"""
    servidor.crear_tarea("Tarea con ciclo de vida")
    pagina.abrir()
    secuencia = [("en_progreso", "En progreso"), ("completada", "Completada"), ("pendiente", "Pendiente")]
    for valor, etiqueta in secuencia:
        pagina.cambiar_estado("Tarea con ciclo de vida", valor)
        pagina.esperar(lambda e=etiqueta: pagina.datos_tarjeta("Tarea con ciclo de vida")["estado"] == e, f"estado {etiqueta}")
        evidencia.capturar(f"Estado actualizado a {etiqueta}")
        assert servidor.listar_tareas()[0]["estado"] == valor


def test_nuevo_estado_persiste_tras_recargar(pagina, servidor, evidencia):
    """El nuevo estado se conserva después de recargar la página"""
    servidor.crear_tarea("Tarea persistente")
    pagina.abrir()
    pagina.cambiar_estado("Tarea persistente", "en_progreso")
    pagina.esperar_mensaje('Estado actualizado a "En progreso"')
    pagina.abrir()
    evidencia.capturar("Tras recargar, la tarea sigue 'En progreso'")

    assert pagina.datos_tarjeta("Tarea persistente")["estado"] == "En progreso"


def test_identificar_pendientes_y_completadas(pagina, servidor, evidencia):
    """Se distinguen las tareas pendientes de las completadas"""
    servidor.crear_tarea("Pendiente 1", estado="pendiente")
    servidor.crear_tarea("Hecha 1", estado="completada")
    servidor.crear_tarea("Pendiente 2", estado="pendiente")
    pagina.abrir()
    evidencia.capturar("Listado mezclando tareas pendientes y completadas")

    assert pagina.estados_en_pantalla() == {
        "Pendiente 1": "Pendiente", "Hecha 1": "Completada", "Pendiente 2": "Pendiente",
    }
