# Lecciones aprendidas

> Las secciones 1–5 describen lo que realmente ocurrió al construir el proyecto. Añade en la sección 6 las experiencias propias del equipo (por ejemplo, el primer pipeline en rojo).

## 1. Diseñar para poder probar
Inyectar la base de datos y el logger en `createApp` permitió probar la API con SQLite en memoria, sin archivos ni ruido en los logs.

## 2. Reducir dependencias reduce riesgos
Se eligió `node:sqlite` en lugar de un paquete nativo (`better-sqlite3`): no hay compilación en Docker ni en CI. A cambio hay que exigir Node ≥ 22.13 (se actualizó el Dockerfile y el workflow, que en la plantilla usaban Node 20).

## 3. Las pruebas encuentran fallos de diseño
Al planear la prueba "falla la base de datos → 500" se detectó que `/metrics` también fallaría porque el gauge de tareas consultaba SQLite. Se corrigió para que `/metrics` siga respondiendo. Un sistema de monitoreo no debe caerse junto con lo que monitorea.

## 4. Verificar en un navegador real descubre errores que el código no muestra
La prueba con Playwright encontró un desbordamiento horizontal en pantallas de 375 px (filtros sin `flex-wrap`). Se corrigió y se repitió la prueba.

## 5. Ser honestos con los resultados
El entorno de desarrollo no tenía internet ni Docker. En lugar de afirmar que todo funcionaba, se documentó qué está verificado y qué no (ver `docs/PRUEBAS.md`).

## Desafíos y soluciones

| Desafío | Solución |
|---|---|
| Jest 29 y el prefijo `node:sqlite` | Carga con `process.getBuiltinModule` |
| Etiquetas con alta cardinalidad en Prometheus | Usar la ruta plantilla (`/api/tareas/:id`) |
| Permisos de volúmenes con usuario no-root | Crear y `chown` de `/app/data` y `/app/logs` en el Dockerfile |
| GitHub Pages no sirve para una app con API | Se reemplazó por publicación de imagen en ghcr.io |
| No se pudo generar `package-lock.json` | Documentado: generar con el primer `npm install` y pasar a `npm ci` |

## 6. Experiencias del equipo
_(completar tras ejecutar el pipeline: errores encontrados, tiempos, qué haríamos distinto)_
