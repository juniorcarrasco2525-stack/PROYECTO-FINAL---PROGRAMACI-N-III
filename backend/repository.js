'use strict';
const { ESTADOS } = require('./validators');

const COLUMNAS_EDITABLES = ['titulo', 'descripcion', 'estado', 'prioridad'];

//Acceso a datos de la tabla "tareas". Recibe la conexión SQLite y un reloj inyectable. 
function createTaskRepository(db, { ahora = () => new Date().toISOString() } = {}) {
  const sqlInsertar = db.prepare(
    'INSERT INTO tareas (titulo, descripcion, estado, prioridad, fecha_creacion, fecha_actualizacion) VALUES (?, ?, ?, ?, ?, ?)'
  );
  const sqlObtener = db.prepare('SELECT * FROM tareas WHERE id = ?');
  const sqlEliminar = db.prepare('DELETE FROM tareas WHERE id = ?');
  const sqlContar = db.prepare('SELECT estado, COUNT(*) AS total FROM tareas GROUP BY estado');

  const normalizar = (fila) => (fila ? { ...fila } : null);

  function crear({ titulo, descripcion = '', estado = 'pendiente', prioridad = 'media' }) {
    const ts = ahora();
    const r = sqlInsertar.run(titulo, descripcion, estado, prioridad, ts, ts);
    return obtener(Number(r.lastInsertRowid));
  }

  function obtener(id) {
    return normalizar(sqlObtener.get(id));
  }

  function listar({ estado, prioridad, q } = {}) {
    const where = [];
    const params = [];
    if (q) {
      // Búsqueda por título (sin distinguir mayúsculas); se escapan los comodines de LIKE.
      where.push("titulo LIKE ? ESCAPE '\\'");
      params.push(`%${String(q).replace(/[\\%_]/g, (c) => `\\${c}`)}%`);
    }
    if (estado) { where.push('estado = ?'); params.push(estado); }
    if (prioridad) { where.push('prioridad = ?'); params.push(prioridad); }
    const sql = `SELECT * FROM tareas ${where.length ? 'WHERE ' + where.join(' AND ') : ''} ORDER BY id DESC`;
    return db.prepare(sql).all(...params).map(normalizar);
  }

  // Actualiza solo las columnas permitidas. Devuelve la tarea actualizada o null si no existe. 
  function actualizar(id, cambios) {
    if (!obtener(id)) return null;
    const campos = COLUMNAS_EDITABLES.filter((c) => cambios[c] !== undefined);
    if (campos.length > 0) {
      const set = campos.map((c) => `${c} = ?`).join(', ');
      db.prepare(`UPDATE tareas SET ${set}, fecha_actualizacion = ? WHERE id = ?`)
        .run(...campos.map((c) => cambios[c]), ahora(), id);
    }
    return obtener(id);
  }

  function cambiarEstado(id, estado) {
    if (!ESTADOS.includes(estado)) throw new Error(`Estado inválido: ${estado}`);
    return actualizar(id, { estado });
  }

  // Devuelve true si la tarea existía y fue eliminada. 
  function eliminar(id) {
    return Number(sqlEliminar.run(id).changes) > 0;
  }

  // Conteo por estado, incluyendo estados con cero tareas. 
  function contarPorEstado() {
    const conteo = Object.fromEntries(ESTADOS.map((e) => [e, 0]));
    for (const fila of sqlContar.all()) conteo[fila.estado] = Number(fila.total);
    return conteo;
  }

  return { crear, obtener, listar, actualizar, cambiarEstado, eliminar, contarPorEstado };
}

module.exports = { createTaskRepository };
