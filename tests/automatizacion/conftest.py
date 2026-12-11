import base64
import os
import socket
import sqlite3
import subprocess
import tempfile
import time
import json
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from pagina_tareas import PaginaTareas

RAIZ = Path(__file__).resolve().parents[2]  # raíz del proyecto (donde está backend/)


# servidor
def _puerto_libre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Servidor:
    """Controla el proceso `node backend/server.js` usado por las pruebas."""

    def __init__(self, directorio: Path):
        self.puerto = _puerto_libre()
        self.url = f"http://127.0.0.1:{self.puerto}"
        self.db_path = directorio / "tareas-prueba.db"
        self.log_dir = directorio / "logs"
        self.proceso = None

    def iniciar(self):
        entorno = {
            **os.environ,
            "PORT": str(self.puerto),
            "DB_PATH": str(self.db_path),
            "LOG_DIR": str(self.log_dir),
            "LOG_LEVEL": "error",
        }
        self.proceso = subprocess.Popen(
            ["node", "backend/server.js"], cwd=RAIZ, env=entorno,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        limite = time.time() + 20
        while time.time() < limite:
            if self.proceso.poll() is not None:
                raise RuntimeError("El servidor Node terminó al arrancar. ¿Tienes Node.js 22.13+ y ejecutaste 'npm install'?")
            try:
                with urllib.request.urlopen(f"{self.url}/health", timeout=1) as r:
                    if r.status == 200:
                        return
            except (urllib.error.URLError, OSError):
                time.sleep(0.2)
        raise RuntimeError("El servidor no respondió en /health a tiempo")

    def detener(self):
        if self.proceso and self.proceso.poll() is None:
            self.proceso.terminate()
            try:
                self.proceso.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.proceso.kill()
        self.proceso = None

    def reiniciar(self):
        """Simula cerrar y volver a abrir la aplicación (conserva el archivo SQLite)."""
        self.detener()
        self.iniciar()

    #utilidades de datos (API REST) para preparar y verificar escenarios 
    def api(self, metodo, ruta, cuerpo=None):
        datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
        req = urllib.request.Request(
            f"{self.url}{ruta}", data=datos, method=metodo,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                texto = r.read().decode()
                return r.status, (json.loads(texto) if texto else None)
        except urllib.error.HTTPError as e:
            texto = e.read().decode()
            return e.code, (json.loads(texto) if texto else None)

    def crear_tarea(self, titulo, descripcion="", estado="pendiente", prioridad="media"):
        _, tarea = self.api("POST", "/api/tareas", {
            "titulo": titulo, "descripcion": descripcion, "estado": estado, "prioridad": prioridad,
        })
        return tarea

    def listar_tareas(self):
        return self.api("GET", "/api/tareas")[1]

    def borrar_todo(self):
        for t in self.listar_tareas():
            self.api("DELETE", f"/api/tareas/{t['id']}")

    def filas_sqlite(self):
        """Lee directamente el archivo SQLite (sin pasar por la aplicación)."""
        con = sqlite3.connect(self.db_path)
        try:
            con.row_factory = sqlite3.Row
            return [dict(f) for f in con.execute("SELECT * FROM tareas ORDER BY id")]
        finally:
            con.close()


@pytest.fixture(scope="session")
def servidor():
    with tempfile.TemporaryDirectory(prefix="tareas-selenium-") as tmp:
        srv = Servidor(Path(tmp))
        srv.iniciar()
        yield srv
        srv.detener()


@pytest.fixture(autouse=True)
def datos_limpios(servidor):
    """Cada prueba empieza con la base de datos vacía."""
    if servidor.proceso is None or servidor.proceso.poll() is not None:
        servidor.iniciar()
    servidor.borrar_todo()
    yield


#navegador
@pytest.fixture
def driver():
    opciones = Options()
    if os.environ.get("HEADED") != "1":
        opciones.add_argument("--headless=new")
    opciones.add_argument("--window-size=1280,800")
    opciones.add_argument("--lang=es-DO")
    opciones.add_argument("--no-sandbox")
    opciones.add_argument("--disable-dev-shm-usage")
    if os.environ.get("CHROME_BIN"):
        opciones.binary_location = os.environ["CHROME_BIN"]
    nav = webdriver.Chrome(options=opciones)  # Selenium Manager descarga chromedriver solo
    yield nav
    nav.quit()


@pytest.fixture
def pagina(driver, servidor):
    return PaginaTareas(driver, servidor.url)


#evidencias
class Evidencia:
    def __init__(self, driver):
        self.driver = driver
        self.items = []  # (tipo, nombre, contenido)

    def capturar(self, descripcion):
        """Toma una captura de pantalla y la deja adjunta en el reporte HTML."""
        png = self.driver.get_screenshot_as_base64()
        self.items.append(("png", descripcion, png))

    def nota(self, texto):
        """Deja una línea de texto en el reporte (útil para diálogos del navegador)."""
        self.items.append(("texto", "Nota", texto))


@pytest.fixture
def evidencia(driver):
    return Evidencia(driver)


def _historia_de(item):
    nombre = item.module.__name__  # test_hu03_consultar -> HU-03
    return f"HU-{nombre.split('_')[1][2:]}" if nombre.startswith("test_hu") else ""


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    resultado = yield
    reporte = resultado.get_result()
    if reporte.when != "call" and not (reporte.when == "setup" and reporte.failed):
        return
    reporte.historia = _historia_de(item)
    reporte.escenario = (item.function.__doc__ or item.name).strip().splitlines()[0]

    adjuntos = list(getattr(reporte, "extras", []))
    ev = item.funcargs.get("evidencia")
    drv = item.funcargs.get("driver")
    if ev:
        for tipo, nombre, contenido in ev.items:
            adjuntos.append(extras.png(contenido, name=nombre) if tipo == "png" else extras.text(contenido, name=nombre))
    if drv and reporte.when == "call":
        try:  # captura final siempre (también cuando falla)
            etiqueta = "Estado final" if reporte.passed else "Estado al fallar"
            adjuntos.append(extras.png(drv.get_screenshot_as_base64(), name=etiqueta))
        except Exception:
            pass
    reporte.extras = adjuntos


# reporte HTML
def pytest_html_report_title(report):
    report.title = "Reporte de pruebas automatizadas - Sistema de Gestión de Tareas"


def pytest_configure(config):
    try:
        from pytest_metadata.plugin import metadata_key
        config.stash[metadata_key]["Proyecto"] = "Sistema de Gestión de Tareas (Programación III)"
        config.stash[metadata_key]["Herramientas"] = "Python + Selenium WebDriver + pytest + pytest-html"
        config.stash[metadata_key]["Navegador"] = "Google Chrome"
    except Exception:
        pass
    Path(__file__).parent.joinpath("reporte").mkdir(exist_ok=True)


def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Historia</th>")
    cells.insert(3, "<th>Escenario</th>")


def pytest_html_results_table_row(report, cells):
    cells.insert(2, f"<td>{getattr(report, 'historia', '')}</td>")
    cells.insert(3, f"<td>{getattr(report, 'escenario', '')}</td>")
