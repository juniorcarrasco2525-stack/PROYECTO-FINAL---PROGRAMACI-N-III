# Sistema de Gestión de Tareas - DevOps

Proyecto final de **Electiva 1: Introducción a DevOps** (ITLA). Aplicación web de gestión de tareas con un pipeline DevOps completo: control de versiones, integración continua, contenedores, pruebas automatizadas, análisis estático y monitoreo.

> **Integrantes:** _(completar nombres y matrículas)_ · **Repositorio:** _(completar URL de GitHub)_

## Objetivos

- Diseñar e implementar un pipeline CI/CD completo para una aplicación web sencilla.
- Automatizar análisis estático, pruebas y construcción de la imagen Docker en cada cambio.
- Contenerizar la aplicación con persistencia de datos.
- Observar la aplicación en ejecución mediante logs, métricas y alertas.

## Funcionalidades

Crear, listar, consultar, editar y eliminar tareas · cambiar estado (`pendiente`, `en_progreso`, `completada`) · prioridad (`baja`, `media`, `alta`) · fecha de creación y de actualización · filtros por estado y prioridad · validación en cliente y servidor · mensajes de confirmación y de error · interfaz responsive.

## Tecnologías

| Área | Herramienta |
|---|---|
| Frontend | HTML5, CSS3, JavaScript (sin frameworks) |
| Backend | Node.js 22 + Express 4 |
| Base de datos | SQLite (módulo integrado `node:sqlite`) |
| Pruebas | Jest + Supertest |
| Análisis estático | ESLint 9 |
| Contenedores | Docker + Docker Compose |
| CI/CD | GitHub Actions + GitHub Container Registry (ghcr.io) |
| Logs | Winston (JSON, consola + archivos) |
| Métricas y alertas | prom-client + Prometheus (reglas de alerta) |

## Arquitectura (resumen)

```
Navegador ──HTTP──> Express (backend/app.js)
                      ├─ /api/tareas ──> validators ──> repository ──> SQLite (data/tareas.db)
                      ├─ /health   (estado de la app y de la base de datos)
                      ├─ /metrics  ──────────────> Prometheus ──> reglas de alerta
                      └─ Winston ──> consola + logs/app.log + logs/error.log
```
Detalle en [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md).

## Estructura de carpetas

```
backend/        API Express: app, servidor, db, repositorio, validadores, logger, métricas
frontend/       Interfaz (index.html, styles.css, app.js)
tests/unit/     Pruebas unitarias (validadores y repositorio)
tests/integration/  Pruebas de integración de la API con Supertest
monitoring/     Configuración de Prometheus y reglas de alerta
.github/workflows/ci.yml   Pipeline CI/CD
docs/           Documentación y guion de la demostración
evidencias/     Capturas y salidas reales (ver evidencias/README.md)
Dockerfile · docker-compose.yml · eslint.config.js · package.json
```

## Instalación y ejecución local

Requisitos: **Node.js 22.13 o superior** (necesario para `node:sqlite`) y Git.

```bash
npm install
npm start            # http://localhost:3000
```

## Ejecución con Docker

```bash
docker compose up -d --build
docker compose ps    # app en estado "healthy"
```
- Aplicación: http://localhost:3000
- Prometheus: http://localhost:9090 (alertas en la pestaña *Alerts*)

Los datos se guardan en el volumen `tareas-data` y los logs en `tareas-logs`.

## Pruebas y calidad

```bash
npm run lint              # ESLint
npm run test:unit         # pruebas unitarias
npm run test:integration  # pruebas de integración
npm test                  # todas + cobertura (umbral mínimo configurado en package.json)
```

## API

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/api/tareas?estado=&prioridad=` | Lista (filtros opcionales) |
| GET | `/api/tareas/:id` | Consulta una tarea |
| POST | `/api/tareas` | Crea una tarea (`titulo` obligatorio) |
| PUT | `/api/tareas/:id` | Edita campos (al menos uno) |
| PATCH | `/api/tareas/:id/estado` | Cambia el estado |
| DELETE | `/api/tareas/:id` | Elimina (204) |
| GET | `/health` | Salud de la app y de SQLite |
| GET | `/metrics` | Métricas en formato Prometheus |

## Monitoreo

`/health`, `/metrics`, logs en `logs/` (o volumen `tareas-logs`) y alertas `AplicacionCaida`, `ErroresDeServidor` y `LatenciaAlta` en Prometheus. Ver [docs/MANUAL_OPERACIONES.md](docs/MANUAL_OPERACIONES.md).

## Documentación

[Instalación](docs/INSTALACION.md) · [Pipeline](docs/PIPELINE.md) · [Arquitectura](docs/ARQUITECTURA.md) · [Manual de operaciones](docs/MANUAL_OPERACIONES.md) · [Pruebas](docs/PRUEBAS.md) · [Lecciones aprendidas](docs/LECCIONES_APRENDIDAS.md) · [Guion de la demo](docs/GUION_DEMO.md)

## Estado de verificación (honesto)

El proyecto se desarrolló en un entorno **sin acceso a internet ni Docker**, por lo que no se pudieron instalar paquetes npm ni construir la imagen. Detalle en [docs/PRUEBAS.md](docs/PRUEBAS.md#estado-de-verificación). Antes de entregar ejecuta los comandos de arriba y guarda las evidencias en `evidencias/`.
