# Evidencias

## Ya incluidas (reales, generadas durante el desarrollo)

`verificacion-previa/` contiene salidas reales de comprobaciones hechas **antes** de poder instalar dependencias ni usar Docker:

| Archivo | Qué es | Limitación |
|---|---|---|
| `pruebas-unitarias-ejecutor-minimo.txt` | 29 pruebas unitarias ejecutadas con SQLite real | Ejecutor mínimo propio, **no Jest** |
| `persistencia-sqlite.txt` | Escritura, cierre y reapertura de un archivo SQLite | — |
| `frontend-playwright.txt` | Flujo completo de la interfaz y vista de 375 px | Servidor provisional, **no Express** |

## Pendientes: debes generarlas tú

No se incluyeron capturas porque no se pudo ejecutar la aplicación real ni Docker en el entorno de desarrollo, y no se fabrican imágenes. Guarda aquí con estos nombres:

| Archivo | Cómo obtenerlo |
|---|---|
| `01-aplicacion.png` | Navegador en http://localhost:3000 con tareas creadas |
| `02-docker-ps.png` | Terminal con `docker compose ps` (app *healthy*) |
| `03-pipeline-verde.png` | GitHub → Actions con el run exitoso |
| `04-pruebas.png` | Terminal con `npm test` y la tabla de cobertura |
| `05-lint.png` | Terminal con `npm run lint` sin errores |
| `06-prometheus-targets.png` | http://localhost:9090/targets con el objetivo *UP* |
| `07-metricas.png` | `curl localhost:3000/metrics` o consulta en Prometheus |
| `08-alerta.png` | http://localhost:9090/alerts con `ErroresDeServidor` en *Firing* |
| `09-health.png` | `curl localhost:3000/health` |
| `10-logs.png` | `docker compose logs app` o `logs/app.log` |

Guarda también la salida en texto: `npm test 2>&1 | tee evidencias/npm-test.txt`.
