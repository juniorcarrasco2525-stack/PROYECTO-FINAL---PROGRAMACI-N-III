'use strict';
const fs = require('fs');
const path = require('path');
const winston = require('winston');

/** Logger JSON con Winston: consola + archivos persistentes (app.log y error.log). */
function createLogger() {
  const dir = process.env.LOG_DIR || path.join(__dirname, '..', 'logs');
  const enPruebas = process.env.NODE_ENV === 'test';
  const transports = [new winston.transports.Console({ silent: enPruebas })];
  if (!enPruebas) {
    fs.mkdirSync(dir, { recursive: true });
    transports.push(new winston.transports.File({ filename: path.join(dir, 'app.log') }));
    transports.push(new winston.transports.File({ filename: path.join(dir, 'error.log'), level: 'error' }));
  }
  return winston.createLogger({
    level: process.env.LOG_LEVEL || 'info',
    format: winston.format.combine(
      winston.format.timestamp(),
      winston.format.errors({ stack: true }),
      winston.format.json()
    ),
    defaultMeta: { servicio: 'gestion-tareas' },
    transports,
  });
}

module.exports = { createLogger };
