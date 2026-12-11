"""HU-01: Registrar una tarea."""
import pytest

pytestmark = pytest.mark.hu("HU-01")


def test_registrar_tarea_con_titulo_y_descripcion(pagina, servidor, evidencia):
    """Registrar una tarea con título y descripción la guarda y la muestra en el listado"""
    pagina.abrir()
    evidencia.capturar("Pantalla inicial: formulario 'Nueva tarea' y listado vacío")
    pagina.completar_formulario(titulo="Configurar el pipeline CI/CD",
                                descripcion="Crear el workflow de GitHub Actions")
    evidencia.capturar("Formulario completado con título y descripción")
    pagina.guardar()
    pagina.esperar_mensaje("Tarea creada correctamente")
    pagina.esperar(lambda: "Configurar el pipeline CI/CD" in pagina.titulos(), "la tarea aparece en el listado")
    evidencia.capturar("Mensaje de confirmación y nueva tarea visible en el listado")

    datos = pagina.datos_tarjeta("Configurar el pipeline CI/CD")
    assert datos["descripcion"] == "Crear el workflow de GitHub Actions"
    assert pagina.valor("titulo") == "" and pagina.valor("descripcion") == ""  # formulario limpio

    guardadas = servidor.listar_tareas()
    assert len(guardadas) == 1
    assert guardadas[0]["titulo"] == "Configurar el pipeline CI/CD"
    assert guardadas[0]["descripcion"] == "Crear el workflow de GitHub Actions"


def test_titulo_vacio_muestra_error_y_no_guarda(pagina, servidor, evidencia):
    """Validar que el título (campo obligatorio) no pueda quedar vacío"""
    pagina.abrir()
    pagina.completar_formulario(descripcion="Solo escribo la descripción")
    evidencia.capturar("Formulario con el título vacío antes de guardar")
    pagina.guardar()
    pagina.esperar(lambda: pagina.error_titulo() != "", "aparece el error de validación")
    evidencia.capturar("Error de validación: 'El título es obligatorio'")

    assert pagina.error_titulo() == "El título es obligatorio"
    assert pagina.titulo_marcado_invalido()
    assert pagina.tarjetas() == []
    assert servidor.listar_tareas() == []


def test_titulo_con_solo_espacios_es_rechazado(pagina, servidor, evidencia):
    """Un título compuesto solo de espacios se considera vacío"""
    pagina.abrir()
    pagina.completar_formulario(titulo="     ")
    pagina.guardar()
    pagina.esperar(lambda: pagina.error_titulo() != "", "aparece el error de validación")
    evidencia.capturar("Título con solo espacios rechazado")

    assert pagina.error_titulo() == "El título es obligatorio"
    assert servidor.listar_tareas() == []


def test_descripcion_es_opcional(pagina, servidor, evidencia):
    """Se puede registrar una tarea indicando únicamente el título"""
    pagina.abrir()
    pagina.registrar("Revisar correos")
    evidencia.capturar("Tarea registrada sin descripción")

    assert pagina.datos_tarjeta("Revisar correos")["descripcion"] == ""
    assert [t["titulo"] for t in servidor.listar_tareas()] == ["Revisar correos"]
