"""HU-05: Eliminar una tarea."""
import pytest

pytestmark = pytest.mark.hu("HU-05")


def test_pide_confirmacion_y_cancelar_conserva_la_tarea(pagina, servidor, evidencia):
    """Al eliminar se pide confirmación; si se cancela, la tarea permanece"""
    servidor.crear_tarea("Tarea a conservar")
    pagina.abrir()
    evidencia.capturar("Listado antes de intentar eliminar")
    pagina.eliminar("Tarea a conservar")
    texto = pagina.texto_alerta()
    evidencia.nota(f"Diálogo de confirmación mostrado por el navegador: «{texto}»")
    pagina.rechazar_alerta()
    evidencia.capturar("Tras pulsar 'Cancelar' la tarea sigue en el listado")

    assert "Tarea a conservar" in texto
    assert pagina.titulos() == ["Tarea a conservar"]
    assert len(servidor.listar_tareas()) == 1


def test_confirmar_elimina_la_tarea(pagina, servidor, evidencia):
    """Al confirmar, la tarea se elimina y deja de aparecer en el listado"""
    servidor.crear_tarea("Tarea a eliminar")
    pagina.abrir()
    pagina.eliminar("Tarea a eliminar")
    evidencia.nota(f"Diálogo de confirmación: «{pagina.texto_alerta()}»")
    pagina.aceptar_alerta()
    pagina.esperar_mensaje("Tarea eliminada")
    pagina.esperar(lambda: pagina.tarjetas() == [], "la tarea desaparece del listado")
    evidencia.capturar("Mensaje 'Tarea eliminada' y listado sin la tarea")

    assert pagina.mensaje_vacio() == "No hay tareas para mostrar."


def test_tarea_eliminada_no_reaparece_tras_recargar(pagina, servidor, evidencia):
    """Tras recargar, la tarea eliminada tampoco existe en el sistema"""
    tarea = servidor.crear_tarea("Eliminación permanente")
    pagina.abrir()
    pagina.eliminar("Eliminación permanente")
    pagina.aceptar_alerta()
    pagina.esperar_mensaje("Tarea eliminada")
    pagina.abrir()
    evidencia.capturar("Después de recargar la página el listado sigue vacío")

    assert pagina.titulos() == []
    assert servidor.api("GET", f"/api/tareas/{tarea['id']}")[0] == 404


def test_eliminar_una_tarea_no_afecta_a_las_demas(pagina, servidor, evidencia):
    """Solo se elimina la tarea seleccionada; las demás se conservan"""
    for t in ["Tarea A", "Tarea B", "Tarea C"]:
        servidor.crear_tarea(t)
    pagina.abrir()
    evidencia.capturar("Tres tareas antes de eliminar")
    pagina.eliminar("Tarea B")
    pagina.aceptar_alerta()
    pagina.esperar(lambda: "Tarea B" not in pagina.titulos(), "Tarea B desaparece")
    evidencia.capturar("Quedan 'Tarea A' y 'Tarea C'")

    assert sorted(pagina.titulos()) == ["Tarea A", "Tarea C"]
    assert pagina.contador() == 2
