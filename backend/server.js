'use strict';
const { createApp } = require('./app');
const { openDatabase } = require('./db');
const { createLogger } = require('./logger');

const PORT = Number(process.env.PORT) || 3000;
const logger = createLogger();
const db = openDatabase();
const app = createApp({ db, logger });

const server = app.listen(PORT, () => {
  logger.info('servidor_iniciado', { puerto: PORT, entorno: process.env.NODE_ENV || 'development' });
});

// Cierre ordenado: docker stop envía SIGTERM.
function apagar(senal) {
  logger.info('servidor_deteniendo', { senal });
  server.close(() => {
    db.close();
    process.exit(0);
  });
  setTimeout(() => process.exit(1), 10000).unref();
}
process.on('SIGTERM', () => apagar('SIGTERM'));
process.on('SIGINT', () => apagar('SIGINT'));
