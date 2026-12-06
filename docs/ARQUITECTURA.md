# Arquitectura

## Vista general

```
┌──────────────┐  HTTP   ┌──────────────────────────────────────────┐
│  Navegador   │ ──────> │ Express (backend/app.js)                 │
│ frontend/*   │ <────── │  middleware: JSON, métricas, log HTTP    │
└──────────────┘         │  rutas: /api/tareas, /health, /metrics   │
                         └───────┬───────────────┬──────────────────┘
                                 │               │
                  validators → repository     Winston ──> logs/app.log, error.log
                                 │
                            SQLite (data/tareas.db)        Prometheus ──scrape /metrics──> alertas
```

## Componentes (carpeta `backend/`)

| Archivo | Responsabilidad |
|---|---|
| `server.js` | Arranque, puerto, cierre ordenado con SIGTERM/SIGINT |
| `app.js` | `createApp({db, logger})`: middleware, rutas, manejo de errores. Recibe dependencias para poder probarla con BD en memoria |
| `db.js` | Abre SQLite, crea tabla e índice, activa WAL en archivos |
| `repository.js` | CRUD con consultas preparadas (sin concatenar datos del usuario → sin inyección SQL) |
| `validators.js` | Reglas de validación y catálogos de estados/prioridades |
| `logger.js` | Winston en JSON: consola + `app.log` + `error.log` |
| `metrics.js` | prom-client: contadores, histograma de latencia, gauge de tareas por estado |

## Modelo de datos

Tabla `tareas`: `id`, `titulo` (obligatorio, ≤120), `descripcion` (≤500), `estado` (`pendiente|en_progreso|completada`), `prioridad` (`baja|media|alta`), `fecha_creacion`, `fecha_actualizacion` (ISO 8601 UTC). Las restricciones `CHECK` impiden estados inválidos aunque se evite la API.

## Decisiones técnicas

| Decisión | Motivo |
|---|---|
| `node:sqlite` en vez de `better-sqlite3`/`sqlite3` | Sin módulos nativos que compilar en Docker/CI; menos dependencias. Costo: exige Node ≥ 22.13 y emite aviso experimental |
| Carga con `process.getBuiltinModule` | Evita que el resolvedor de Jest 29 rechace el prefijo `node:sqlite` |
| Inyección de dependencias en `createApp` | Pruebas de integración rápidas y aisladas |
| Etiqueta `route` con la ruta plantilla (`/api/tareas/:id`) | Evita explosión de cardinalidad en Prometheus |
| `/health` consulta la BD | Detecta fallos reales, no solo "proceso vivo" |
| Frontend con `textContent` | Evita XSS al mostrar datos del usuario |
| Usuario `node` (no root) en el contenedor | Mínimo privilegio |

## Despliegue

`docker-compose.yml` levanta `app` (puerto 3000, volúmenes `tareas-data` y `tareas-logs`, healthcheck, `restart: unless-stopped`) y `prometheus` (puerto 9090, lee `monitoring/*.yml`).
