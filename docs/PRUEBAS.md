# Pruebas automatizadas

## Comandos

```bash
npm run lint              # ESLint (análisis estático)
npm run test:unit         # tests/unit
npm run test:integration  # tests/integration (Supertest + SQLite en memoria)
npm test                  # todo + cobertura en coverage/ (falla si baja del umbral de package.json)
```

## Pruebas unitarias (`tests/unit/`)

| Archivo | Cubre |
|---|---|
| `validators.test.js` | Validación de **creación** (valores por defecto, título vacío/largo, enumerados inválidos, cuerpos no objeto), de **actualización** (parcial, vacía, campos inválidos), de **estados** y de **identificadores** |
| `repository.test.js` | **Creación** (fecha, ids), **actualización** (fecha_actualizacion), **eliminación**, **cambio de estado**, filtros, restricción `CHECK` de SQLite y conteo por estado, usando SQLite real en memoria y reloj inyectado |

## Pruebas de integración (`tests/integration/api.test.js`, 20 pruebas)

- **POST**: 201 con fecha de creación, 400 con datos inválidos, 400 con JSON malformado.
- **GET** lista (vacía, filtros, filtros inválidos) y **GET /:id** (200, 404, 400).
- **PUT**: edición, 404, 400.
- **PATCH /:id/estado**: cambio, estado inválido, tarea inexistente.
- **DELETE**: 204 y verificación posterior de 404; 404 y 400.
- **Errores**: ruta `/api` desconocida (404 JSON); fallo de base de datos (500) que además se contabiliza en `http_errors_total`.
- **Salud y métricas**: `/health` 200 y 503 con BD cerrada; `/metrics` con contadores, histograma, `tareas_total` y métricas de proceso.
- **Base de datos**: los datos sobreviven al cerrar y reabrir un archivo SQLite.

## Estado de verificación

| Elemento | Estado | Cómo se comprobó |
|---|---|---|
| Sintaxis de todos los `.js` | ✅ Verificado | `node --check` |
| Pruebas unitarias (29 casos) | ✅ Verificado **con un ejecutor mínimo propio**, no con Jest | Salida en `evidencias/verificacion-previa/` |
| Persistencia SQLite en archivo | ✅ Verificado | Escritura, cierre, reapertura y lectura |
| Frontend (crear, editar, estado, filtro, eliminar, validación, 375 px, sin errores JS) | ✅ Verificado contra un **servidor provisional** que reutiliza el repositorio y validadores reales; **no** contra Express | Playwright; salida en `evidencias/verificacion-previa/` |
| YAML (workflow, compose, Prometheus, alertas) | ✅ Sintaxis válida | PyYAML. Las reglas no se validaron con `promtool` |
| Jest, Supertest, cobertura (`npm test`) | ⚠ **No ejecutado** | El entorno no tenía internet para instalar dependencias |
| Pruebas de integración con Express | ⚠ **No ejecutadas** | Igual que arriba |
| ESLint | ⚠ **No ejecutado** | Igual que arriba |
| Winston, prom-client, Express en ejecución real | ⚠ **No ejecutados** | Igual que arriba |
| Docker build / Compose / healthcheck | ⚠ **No ejecutado** | Docker no estaba instalado |
| GitHub Actions | ⚠ **No ejecutado** | Repositorio aún no publicado |

**Riesgos conocidos al correr por primera vez:** (1) el umbral de cobertura (70/60/70/70) es una estimación; ajusta si falla; (2) Jest 29 con `node:sqlite` se mitigó con `process.getBuiltinModule`, pero no se pudo probar; (3) ESLint puede reportar detalles de estilo. Corrige lo que aparezca y vuelve a ejecutar.
