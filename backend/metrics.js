'use strict';
const client = require('prom-client');
const { ESTADOS } = require('./validators');

/**
 * Métricas Prometheus. Cada aplicación tiene su propio registro (útil para pruebas).
 * @param {() => Record<string, number>} contarPorEstado función que devuelve el conteo de tareas por estado
 */
function createMetrics(contarPorEstado = () => ({})) {
  const register = new client.Registry();
  client.collectDefaultMetrics({ register });

  const solicitudes = new client.Counter({
    name: 'http_requests_total',
    help: 'Total de solicitudes HTTP recibidas',
    labelNames: ['method', 'route', 'status'],
    registers: [register],
  });
  const errores = new client.Counter({
    name: 'http_errors_total',
    help: 'Total de respuestas HTTP con error de servidor (5xx)',
    labelNames: ['method', 'route', 'status'],
    registers: [register],
  });
  const duracion = new client.Histogram({
    name: 'http_request_duration_seconds',
    help: 'Duración de las solicitudes HTTP en segundos',
    labelNames: ['method', 'route', 'status'],
    buckets: [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5],
    registers: [register],
  });
  new client.Gauge({
    name: 'tareas_total',
    help: 'Cantidad de tareas almacenadas por estado',
    labelNames: ['estado'],
    registers: [register],
    collect() {
      try {
        const conteo = contarPorEstado();
        for (const estado of ESTADOS) this.set({ estado }, conteo[estado] || 0);
      } catch {
        // Si la base de datos falla, /metrics debe seguir respondiendo con el resto de métricas.
      }
    },
  });

  /** Middleware Express que registra cada solicitud al terminar la respuesta. */
  function middleware(req, res, next) {
    const fin = duracion.startTimer();
    res.on('finish', () => {
      const route = req.route ? `${req.baseUrl}${req.route.path}` : 'no_encontrada';
      const etiquetas = { method: req.method, route, status: String(res.statusCode) };
      solicitudes.inc(etiquetas);
      fin(etiquetas);
      if (res.statusCode >= 500) errores.inc(etiquetas);
    });
    next();
  }

  return { register, middleware };
}

module.exports = { createMetrics };
