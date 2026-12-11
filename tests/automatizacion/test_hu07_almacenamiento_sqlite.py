"""HU-07: Almacenar información de las tareas (SQLite)."""
import sqlite3

import pytest

pytestmark = pytest.mark.hu("HU-07")


def test_la_aplicacion_usa_una_base_de_datos_sqlite(pagina, servidor, evidencia):
    """La información se guarda en un archivo SQLite con la tabla 'tareas'"""
    pagina.abrir()
    pagina.registrar("Verificar el motor de base de datos")
    evidencia.capturar("Tarea registrada desde la interfaz")

    assert servidor.db_path.exists()
    con = sqlite3.connect(servidor.db_path)
    try:
        version = con.execute("select sqlite_version()").fetchone()[0]
        tablas = [f[0] for f in con.execute("select name from sqlite_master where type='table'")]
        columnas = [c[1] for c in con.execute("pragma table_info(tareas)")]
    finally:
        con.close()
    evidencia.nota(f"Archivo SQLite: {servidor.db_path.name} · versión de SQLite: {version} · tablas: {tablas} · columnas de 'tareas': {columnas}")
    assert "tareas" in tablas
    assert {"id", "titulo", "descripcion", "estado", "prioridad", "fecha_creacion"} <= set(columnas)


def test_los_registros_se_guardan_correctamente_en_la_tabla(pagina, servidor, evidencia):
    """Lo registrado en pantalla queda guardado, campo por campo, en la tabla tareas"""
    pagina.abrir()
    pagina.registrar("Guardar en SQLite", descripcion="Fila verificada directamente", prioridad="alta", estado="en_progreso")
    evidencia.capturar("Tarea registrada con prioridad alta y estado En progreso")

    filas = servidor.filas_sqlite()
    assert len(filas) == 1
    fila = filas[0]
    assert fila["titulo"] == "Guardar en SQLite"
    assert fila["descripcion"] == "Fila verificada directamente"
    assert (fila["prioridad"], fila["estado"]) == ("alta", "en_progreso")
    assert fila["fecha_creacion"]


def test_la_informacion_se_conserva_despues_de_reiniciar_la_aplicacion(pagina, servidor, evidencia):
    """Tras detener y volver a iniciar el servidor, las tareas siguen ahí"""
    pagina.abrir()
    pagina.registrar("Sobrevive al reinicio", descripcion="Debe seguir guardada")
    pagina.registrar("Segunda tarea persistente")
    evidencia.capturar("Dos tareas registradas antes del reinicio")

    servidor.reiniciar()
    evidencia.nota("El servidor Node se detuvo y se volvió a iniciar usando el mismo archivo SQLite")
    pagina.abrir()
    evidencia.capturar("Después del reinicio las dos tareas siguen en el listado")

    assert sorted(pagina.titulos()) == ["Segunda tarea persistente", "Sobrevive al reinicio"]
    assert pagina.datos_tarjeta("Sobrevive al reinicio")["descripcion"] == "Debe seguir guardada"


def test_se_pueden_consultar_los_registros_almacenados(pagina, servidor, evidencia):
    """Un registro insertado directamente en SQLite se muestra en la aplicación y en la API"""
    con = sqlite3.connect(servidor.db_path)
    try:
        con.execute(
            "insert into tareas (titulo, descripcion, estado, prioridad, fecha_creacion, fecha_actualizacion) "
            "values (?, ?, ?, ?, ?, ?)",
            ("Insertada directo en la BD", "Sin pasar por la interfaz", "completada", "baja",
             "2026-12-01T10:00:00.000Z", "2026-12-01T10:00:00.000Z"),
        )
        con.commit()
    finally:
        con.close()
    pagina.abrir()
    evidencia.capturar("La tarea insertada directamente en SQLite aparece en el listado")

    datos = pagina.datos_tarjeta("Insertada directo en la BD")
    assert datos["estado"] == "Completada" and datos["prioridad"] == "Prioridad baja"
    assert [t["titulo"] for t in servidor.listar_tareas()] == ["Insertada directo en la BD"]
