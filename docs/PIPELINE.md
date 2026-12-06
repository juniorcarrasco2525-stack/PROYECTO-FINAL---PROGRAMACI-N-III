# Documentación del pipeline CI/CD

Archivo: `.github/workflows/ci.yml`. Se ejecuta en cada **push** y **pull request** hacia `main`.

```
 push / PR ──> [lint] ──┐
                        ├──> [docker: build → verificar /health y /metrics → publicar en ghcr.io*]
              [test] ───┘
                          * solo en push a main
```

## Trabajos

| Trabajo | Qué hace | Falla cuando |
|---|---|---|
| `lint` | Checkout, Node 22, `npm install`, `npm run lint` (ESLint) | Hay errores de estilo o código no usado, `==`, etc. |
| `test` | `npm run test:unit`, `npm run test:integration`, `npm test` (cobertura con umbral) y sube el informe como artefacto | Falla una prueba o la cobertura baja del umbral |
| `docker` | Construye la imagen, la ejecuta, comprueba `/health` y `/metrics`; si es push a `main` la publica en `ghcr.io/<usuario>/<repo>` con etiquetas `latest` y el SHA | La imagen no se construye o el contenedor no responde |

`docker` depende de `lint` y `test` (`needs`), así que nunca se publica una imagen con pruebas rojas.

## Decisiones

- **Sin paso "build" de aplicación:** el proyecto es JavaScript sin transpilación; la "construcción" es la imagen Docker.
- **Despliegue:** se publica la imagen en GitHub Container Registry con el `GITHUB_TOKEN` (sin credenciales propias). No se despliega a un servidor porque requeriría infraestructura externa; para desplegar basta `docker pull ghcr.io/<usuario>/<repo>:latest` en cualquier servidor con Docker.
- **Sin `package-lock.json`:** no se pudo generar sin internet. Tras el primer `npm install` en tu PC, haz commit del lock y cambia `npm install` por `npm ci` en el workflow para builds reproducibles.
- **GitHub Pages descartado:** el frontend necesita la API, así que publicarlo como sitio estático no funcionaría.

## Cómo reproducirlo / comprobarlo

1. Haz push a `main` y abre **Actions**: deben aparecer los tres trabajos en verde.
2. Para ver el pipeline en rojo: rompe una prueba (por ejemplo cambia un `toBe(201)` por `toBe(200)`), haz push en una rama y abre un pull request.
3. Imagen publicada: pestaña **Packages** del repositorio. Si el paquete queda privado, cámbialo a público en la configuración del paquete.

## Estado

Este workflow **no se ha ejecutado todavía**: requiere publicar el repositorio. El YAML sí fue validado sintácticamente.
