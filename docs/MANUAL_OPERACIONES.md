# Manual de operaciones

## Arranque y parada

| Acción | Comando |
|---|---|
| Iniciar | `docker compose up -d --build` |
| Estado | `docker compose ps` (la app debe verse `healthy`) |
| Detener (conserva datos) | `docker compose down` |
| Reiniciar la app | `docker compose restart app` |
| Borrar también los datos | `docker compose down -v` ⚠ |

## Salud

```bash
curl -s http://localhost:3000/health
# {"estado":"ok","baseDeDatos":"ok","version":"1.0.0","segundosActivo":12}
```
Devuelve **503** si SQLite no responde. Docker usa este endpoint como healthcheck.

## Logs (Winston)

Formato JSON, un evento por línea. Eventos: `servidor_iniciado`, `solicitud_http`, `tarea_creada|actualizada|estado_cambiado|eliminada`, `error_no_controlado`, `health_fallido`. Nivel según estado HTTP: 2xx/3xx `info`, 4xx `warn`, 5xx `error`.

```bash
docker compose logs -f app                           # consola
docker compose exec app tail -n 20 /app/logs/app.log # archivo persistente
docker compose exec app cat /app/logs/error.log      # solo errores
```
Local (sin Docker): carpeta `logs/`. Cambiar detalle: variable `LOG_LEVEL` (`debug`, `info`, `warn`, `error`).

## Métricas (Prometheus)

`GET /metrics` expone: `http_requests_total{method,route,status}`, `http_errors_total` (5xx), `http_request_duration_seconds` (histograma), `tareas_total{estado}` y métricas de proceso (`process_*`, `nodejs_*`).

Consultas útiles en http://localhost:9090/graph:
- `sum(rate(http_requests_total[1m]))` — solicitudes por segundo
- `increase(http_errors_total[5m])` — errores 5xx recientes
- `histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))` — latencia p95
- `tareas_total` — tareas por estado

## Alertas (`monitoring/alerts.yml`)

| Alerta | Condición | Severidad |
|---|---|---|
| `AplicacionCaida` | `up == 0` durante 1 min | critical |
| `ErroresDeServidor` | algún 5xx en 5 min | warning |
| `LatenciaAlta` | p95 > 1 s durante 5 min | warning |

Se visualizan en http://localhost:9090/alerts. No hay Alertmanager (no se envían correos); la detección es verificable en la interfaz de Prometheus.

**Validar reglas:** `docker compose exec prometheus promtool check rules /etc/prometheus/alerts.yml`

**Provocar `ErroresDeServidor`:**
```bash
ENABLE_DEBUG_ENDPOINTS=true docker compose up -d app
curl -i http://localhost:3000/api/debug/error      # responde 500
```
En unos segundos `/alerts` mostrará la alerta en *Firing*. Después vuelve a desactivar: `docker compose up -d app`.

**Provocar `AplicacionCaida`:** `docker compose stop app`, esperar ~1–2 min, mirar `/alerts`; recuperar con `docker compose start app`.

## Copias de seguridad de la base de datos

```bash
docker compose cp app:/app/data/tareas.db ./respaldo-tareas.db
```
(Con WAL activo, detén la app primero para una copia consistente: `docker compose stop app`.)

## Solución de problemas

| Problema | Qué revisar |
|---|---|
| App `unhealthy` | `docker compose logs app`; probar `/health` |
| `/health` 503 | Permisos o corrupción de `/app/data/tareas.db`; restaurar respaldo |
| Prometheus sin datos | http://localhost:9090/targets: el objetivo `gestion-tareas` debe estar *UP* |
| Muchos 400 en logs | Clientes enviando datos inválidos (nivel `warn`, no es fallo del servidor) |
