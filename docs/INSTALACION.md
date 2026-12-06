# Guía de instalación

## 1. Requisitos

| Herramienta | Versión | Para qué |
|---|---|---|
| Node.js | **22.13 o superior** | Ejecutar la app (`node:sqlite` viene integrado) |
| Git | cualquiera reciente | Control de versiones |
| Docker Desktop / Engine + Compose v2 | opcional | Contenedores y monitoreo |
| Cuenta de GitHub | gratuita | Repositorio público y Actions |

Verifica: `node -v` (debe mostrar v22.13 o mayor), `git --version`, `docker --version`, `docker compose version`.

> Con Node 20 la aplicación **no arranca** porque `node:sqlite` no existe. Actualiza Node.

## 2. Ejecución local (sin Docker)

```bash
git clone <URL_DEL_REPOSITORIO>
cd <carpeta>
npm install
npm start
```
Abre http://localhost:3000. Node mostrará un aviso `ExperimentalWarning: SQLite` (es normal en Node 22). La base de datos se crea sola en `data/tareas.db` y los logs en `logs/`.

Variables de entorno opcionales: `PORT` (3000), `DB_PATH`, `LOG_DIR`, `LOG_LEVEL`, `ENABLE_DEBUG_ENDPOINTS`.

## 3. Ejecución con Docker Compose

```bash
docker compose up -d --build
docker compose ps
```
- App: http://localhost:3000 · Prometheus: http://localhost:9090.
- Para cambiar el puerto: copia `.env.example` a `.env` y edita `APP_PORT`.
- Detener: `docker compose down` (conserva datos). Borrar datos: `docker compose down -v`.

## 4. Pruebas

```bash
npm run lint
npm test
```

## 5. Publicar en GitHub

```bash
git remote add origin https://github.com/TU_USUARIO/TU_REPO.git   # repositorio público y vacío
git push -u origin main
```
Luego abre la pestaña **Actions** del repositorio. La imagen publicada aparecerá en **Packages** (ghcr.io). No se necesitan secretos: el workflow usa el `GITHUB_TOKEN` automático.

## 6. Problemas frecuentes

| Síntoma | Causa y solución |
|---|---|
| `Cannot find module 'node:sqlite'` | Node < 22.5. Instala Node 22.13+. |
| Puerto 3000 ocupado | Cambia `PORT` o `APP_PORT`. |
| `permission denied` al escribir en `/app/data` (Docker) | Volumen creado con otro propietario: `docker compose down -v` y vuelve a levantar. |
| Prometheus no arranca | Revisa `docker compose logs prometheus`; valida reglas con `promtool` (ver manual de operaciones). |
