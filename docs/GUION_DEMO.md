# Guion de la demostración en vivo (≈10 min)

**Antes de empezar:** `docker compose down -v` (arranque limpio), terminal en la carpeta del proyecto, navegador con pestañas: GitHub (Actions), http://localhost:3000, http://localhost:9090. Haz una corrida previa completa: así sabrás que todo funciona.

## 1. La aplicación funcionando
```bash
docker compose up -d --build
docker compose ps
```
Mostrar que `gestion-tareas` está **healthy** y `prometheus` *Up*. Abrir http://localhost:3000.

## 2. Crear y editar una tarea
1. Intentar crear con el título vacío → aparece el error de validación.
2. Crear "Preparar demo" con prioridad **Alta**.
3. Pulsar **Editar**, cambiar el título y guardar. Cambiar el estado con el selector. Mostrar el filtro y la fecha de creación.

## 3. Persistencia en SQLite
```bash
docker compose restart app          # o: docker compose down  (sin -v)  y luego up -d
curl -s http://localhost:3000/api/tareas
```
Refrescar el navegador: la tarea sigue ahí porque vive en el volumen `tareas-data`.
Opcional: `docker volume ls | grep tareas`.

## 4. Contenedores Docker activos
```bash
docker compose ps
docker images | grep gestion-tareas
docker inspect --format '{{.State.Health.Status}}' gestion-tareas
```

## 5. Pipeline de GitHub Actions
Abrir la pestaña **Actions**: mostrar el último run en verde con `lint`, `test` y `docker`; abrir el paso "Verificar que el contenedor arranca y responde en /health". Mostrar **Packages** con la imagen en ghcr.io.
*(Opcional, muy convincente)* Subir en una rama un cambio que rompa una prueba, mostrar el ✗ rojo en el pull request, corregir y mostrar el ✓ verde.

## 6. Pruebas automatizadas
```bash
npm run lint
npm test
```
Señalar el número de pruebas, que todas pasan y la tabla de cobertura.

## 7. Logs
```bash
docker compose logs --tail 15 app
docker compose exec app tail -n 5 /app/logs/app.log
curl -s -X POST localhost:3000/api/tareas -H "Content-Type: application/json" -d '{"titulo":""}'
docker compose logs --tail 3 app    # aparece un evento "warn" con estado 400
```

## 8. Métricas de Prometheus
```bash
curl -s localhost:3000/metrics | grep -E "^(http_requests_total|tareas_total)"
```
En http://localhost:9090/graph ejecutar `sum(rate(http_requests_total[1m]))` y `tareas_total`. En **Status → Targets** mostrar `gestion-tareas` en *UP*.

**Alerta en vivo:**
```bash
ENABLE_DEBUG_ENDPOINTS=true docker compose up -d app
curl -i localhost:3000/api/debug/error
```
Esperar ~20 s y mostrar http://localhost:9090/alerts con `ErroresDeServidor` en *Firing*. Al terminar: `docker compose up -d app`.

## 9. Endpoint de salud
```bash
curl -s localhost:3000/health
docker compose stop app && curl -i localhost:3000/health   # sin respuesta
docker compose start app
```

## Preguntas probables
- *¿Por qué `node:sqlite`?* Sin dependencias nativas; ver `docs/ARQUITECTURA.md`.
- *¿Dónde está el despliegue?* Imagen publicada en ghcr.io por el pipeline; cualquier servidor con Docker puede ejecutarla.
- *¿Por qué no Alertmanager?* Alcance básico: las alertas se evalúan y se ven en Prometheus.
- *¿Qué mejorarías?* `package-lock.json` + `npm ci`, Alertmanager con notificaciones, Grafana, autenticación.
