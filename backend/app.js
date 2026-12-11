'use strict';
const express = require('express');
const path = require('path');
const { openDatabase } = require('./db');
const { createTaskRepository } = require('./repository');
const { createLogger } = require('./logger');
const { createMetrics } = require('./metrics');
const {
  validarCreacion, validarActualizacion, validarCambioEstado, parsearId, ESTADOS, PRIORIDADES,
} = require('./validators');

const VERSION = require('../package.json').version;

/**
 * Crea la aplicación Express. Las dependencias se inyectan para poder probarla
 * con una base de datos en memoria y sin escribir logs.
 */
function createApp({ db = openDatabase(), logger = createLogger() } = {}) {
  const repo = createTaskRepository(db);
  const metrics = createMetrics(() => repo.contarPorEstado());
  const inicio = Date.now();
  const app = express();

  app.disable('x-powered-by');
  app.use(express.json({ limit: '100kb' }));
  app.use(metrics.middleware);

  // Registro de solicitudes HTTP.
  app.use((req, res, next) => {
    const t0 = process.hrtime.bigint();
    res.on('finish', () => {
      const ms = Number(process.hrtime.bigint() - t0) / 1e6;
      const ruido = req.path === '/metrics' || req.path === '/health';
      let nivel = ruido ? 'debug' : 'info';
      if (res.statusCode >= 500) nivel = 'error';
      else if (res.statusCode >= 400) nivel = 'warn';
      logger.log(nivel, 'solicitud_http', {
        metodo: req.method, ruta: req.originalUrl, estado: res.statusCode, ms: Math.round(ms * 100) / 100,
      });
    });
    next();
  });

  app.use(express.static(path.join(__dirname, '..', 'frontend')));

  //Salud y métricas
  app.get('/health', (_req, res) => {
    try {
      db.prepare('SELECT 1').get();
      res.json({
        estado: 'ok', baseDeDatos: 'ok', version: VERSION,
        segundosActivo: Math.round((Date.now() - inicio) / 1000),
      });
    } catch (err) {
      logger.error('health_fallido', { error: err.message });
      res.status(503).json({ estado: 'error', baseDeDatos: 'error' });
    }
  });

  app.get('/metrics', async (_req, res, next) => {
    try {
      res.set('Content-Type', metrics.register.contentType);
      res.send(await metrics.register.metrics());
    } catch (err) { next(err); }
  });

  //API de tareas 
  const api = express.Router();

  const idInvalido = (res) => res.status(400).json({ error: 'Identificador inválido', detalles: ['El id debe ser un entero positivo'] });
  const noEncontrada = (res) => res.status(404).json({ error: 'Tarea no encontrada' });
  const invalido = (res, errores) => res.status(400).json({ error: 'Datos inválidos', detalles: errores });

  api.get('/tareas', (req, res) => {
    const { estado, prioridad, q } = req.query;
    if (q !== undefined && typeof q !== 'string') return invalido(res, ['El término de búsqueda debe ser texto']);
    if (estado !== undefined && !ESTADOS.includes(estado)) return invalido(res, [`Estado inválido: debe ser uno de ${ESTADOS.join(', ')}`]);
    if (prioridad !== undefined && !PRIORIDADES.includes(prioridad)) return invalido(res, [`Prioridad inválida: debe ser una de ${PRIORIDADES.join(', ')}`]);
    res.json(repo.listar({ estado, prioridad, q: q ? q.trim() : undefined }));
  });

  api.get('/tareas/:id', (req, res) => {
    const id = parsearId(req.params.id);
    if (id === null) return idInvalido(res);
    const tarea = repo.obtener(id);
    return tarea ? res.json(tarea) : noEncontrada(res);
  });

  api.post('/tareas', (req, res) => {
    const r = validarCreacion(req.body);
    if (!r.valido) return invalido(res, r.errores);
    const tarea = repo.crear(r.valor);
    logger.info('tarea_creada', { id: tarea.id });
    return res.status(201).json(tarea);
  });

  api.put('/tareas/:id', (req, res) => {
    const id = parsearId(req.params.id);
    if (id === null) return idInvalido(res);
    const r = validarActualizacion(req.body);
    if (!r.valido) return invalido(res, r.errores);
    const tarea = repo.actualizar(id, r.valor);
    if (!tarea) return noEncontrada(res);
    logger.info('tarea_actualizada', { id });
    return res.json(tarea);
  });

  api.patch('/tareas/:id/estado', (req, res) => {
    const id = parsearId(req.params.id);
    if (id === null) return idInvalido(res);
    const r = validarCambioEstado(req.body);
    if (!r.valido) return invalido(res, r.errores);
    const tarea = repo.cambiarEstado(id, r.valor.estado);
    if (!tarea) return noEncontrada(res);
    logger.info('tarea_estado_cambiado', { id, estado: tarea.estado });
    return res.json(tarea);
  });

  api.delete('/tareas/:id', (req, res) => {
    const id = parsearId(req.params.id);
    if (id === null) return idInvalido(res);
    if (!repo.eliminar(id)) return noEncontrada(res);
    logger.info('tarea_eliminada', { id });
    return res.status(204).end();
  });

  // Solo para demostrar alertas y logs de error; desactivado por defecto.
  if (process.env.ENABLE_DEBUG_ENDPOINTS === 'true') {
    api.get('/debug/error', () => { throw new Error('Error provocado para la demostración de alertas'); });
  }

  api.use((_req, res) => res.status(404).json({ error: 'Ruta no encontrada' }));
  app.use('/api', api);

  //Manejo de errores 
  app.use((err, req, res, _next) => {
    if (err.type === 'entity.parse.failed') {
      return res.status(400).json({ error: 'JSON malformado', detalles: ['El cuerpo de la solicitud no es JSON válido'] });
    }
    if (err.type === 'entity.too.large') {
      return res.status(413).json({ error: 'El cuerpo de la solicitud es demasiado grande' });
    }
    logger.error('error_no_controlado', { metodo: req.method, ruta: req.originalUrl, error: err.message, stack: err.stack });
    return res.status(500).json({ error: 'Error interno del servidor' });
  });

  return app;
}

module.exports = { createApp };
