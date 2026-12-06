'use strict';
const fs = require('fs');
const path = require('path');

// SQLite integrado en Node.js (node:sqlite, Node >= 22.13): sin dependencias nativas que compilar.
// Se usa process.getBuiltinModule para evitar que el resolvedor de Jest rechace el prefijo "node:sqlite".
function loadSqlite() {
  if (typeof process.getBuiltinModule === 'function') {
    const mod = process.getBuiltinModule('node:sqlite');
    if (mod) return mod;
  }
  return require('node:sqlite');
}

const DEFAULT_DB_PATH = path.join(__dirname, '..', 'data', 'tareas.db');

const SCHEMA = `
  CREATE TABLE IF NOT EXISTS tareas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    descripcion TEXT NOT NULL DEFAULT '',
    estado TEXT NOT NULL DEFAULT 'pendiente'
      CHECK (estado IN ('pendiente', 'en_progreso', 'completada')),
    prioridad TEXT NOT NULL DEFAULT 'media'
      CHECK (prioridad IN ('baja', 'media', 'alta')),
    fecha_creacion TEXT NOT NULL,
    fecha_actualizacion TEXT NOT NULL
  );
  CREATE INDEX IF NOT EXISTS idx_tareas_estado ON tareas (estado);
`;

/** Abre (y crea si hace falta) la base de datos SQLite. Usa ':memory:' en pruebas. */
function openDatabase(file = process.env.DB_PATH || DEFAULT_DB_PATH) {
  const { DatabaseSync } = loadSqlite();
  if (file !== ':memory:') fs.mkdirSync(path.dirname(file), { recursive: true });
  const db = new DatabaseSync(file);
  if (file !== ':memory:') db.exec('PRAGMA journal_mode = WAL;');
  db.exec(SCHEMA);
  return db;
}

module.exports = { openDatabase, DEFAULT_DB_PATH };
