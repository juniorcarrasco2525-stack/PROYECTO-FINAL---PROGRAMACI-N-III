"""HU-08: Consultar el estado de las tareas (identificación visual)."""
import pytest

pytestmark = pytest.mark.hu("HU-08")


def test_cada_tarea_muestra_su_estado(pagina, servidor, evidencia):
    """Cada tarjeta muestra una etiqueta con su estado"""
    servidor.crear_tarea("Por hacer", estado="pendiente")
    servidor.crear_tarea("Trabajando en ella", estado="en_progreso")
    servidor.crear_tarea("Terminada", estado="completada")
    pagina.abrir()
    evidencia.capturar("Tres tareas, cada una con su etiqueta de estado")

    assert pagina.estados_en_pantalla() == {
        "Por hacer": "Pendiente", "Trabajando en ella": "En progreso", "Terminada": "Completada",
    }


def test_tareas_pendientes_y_completadas_se_diferencian_visualmente(pagina, servidor, evidencia):
    """Una tarea completada se ve distinta (tachada y en gris) a una pendiente"""
    servidor.crear_tarea("Tarea pendiente", estado="pendiente")
    servidor.crear_tarea("Tarea completada", estado="completada")
    pagina.abrir()
    evidencia.capturar("Pendiente (texto normal) frente a completada (texto tachado)")

    assert "completada" in pagina.datos_tarjeta("Tarea completada")["clases"]
    assert "pendiente" in pagina.datos_tarjeta("Tarea pendiente")["clases"]
    assert "line-through" in pagina.estilo_titulo("Tarea completada", "text-decoration-line")
    assert "line-through" not in pagina.estilo_titulo("Tarea pendiente", "text-decoration-line")
    assert pagina.estilo_titulo("Tarea completada", "color") != pagina.estilo_titulo("Tarea pendiente", "color")


def test_estado_mostrado_coincide_con_el_almacenado(pagina, servidor, evidencia):
    """El estado en pantalla es el mismo que está guardado en la base de datos"""
    servidor.crear_tarea("Uno", estado="pendiente")
    servidor.crear_tarea("Dos", estado="en_progreso")
    servidor.crear_tarea("Tres", estado="completada")
    pagina.abrir()
    evidencia.capturar("Estados en pantalla")

    etiquetas = {"pendiente": "Pendiente", "en_progreso": "En progreso", "completada": "Completada"}
    esperado = {f["titulo"]: etiquetas[f["estado"]] for f in servidor.filas_sqlite()}
    assert pagina.estados_en_pantalla() == esperado


def test_cambio_de_estado_se_refleja_en_la_interfaz(pagina, servidor, evidencia):
    """Al cambiar el estado, la etiqueta y el estilo visual se actualizan"""
    servidor.crear_tarea("Tarea que cambia")
    pagina.abrir()
    antes = pagina.estilo_titulo("Tarea que cambia", "text-decoration-line")
    evidencia.capturar("Antes: tarea pendiente")
    pagina.cambiar_estado("Tarea que cambia", "completada")
    pagina.esperar(lambda: "completada" in pagina.datos_tarjeta("Tarea que cambia")["clases"], "la tarjeta cambia a completada")
    evidencia.capturar("Después: tarea completada y tachada")

    assert "line-through" not in antes
    assert pagina.datos_tarjeta("Tarea que cambia")["estado"] == "Completada"
    assert "line-through" in pagina.estilo_titulo("Tarea que cambia", "text-decoration-line")
