const { openDatabase } = require('../../backend/db');
const { createTaskRepository } = require('../../backend/repository');

describe('Repositorio de tareas (SQLite en memoria)', () => {
  let db;
  let repo;
  let reloj;

  beforeEach(() => {
    db = openDatabase(':memory:');
    reloj = 0;
    repo = createTaskRepository(db, { ahora: () => `2026-01-01T00:00:0${reloj++}.000Z` });
  });
  afterEach(() => db.close());

  test('crea una tarea con fecha de creación y valores por defecto', () => {
    const t = repo.crear({ titulo: 'Escribir pruebas' });
    expect(t).toMatchObject({
      id: 1, titulo: 'Escribir pruebas', descripcion: '', estado: 'pendiente', prioridad: 'media',
      fecha_creacion: '2026-01-01T00:00:00.000Z',
    });
  });

  test('asigna identificadores consecutivos', () => {
    expect(repo.crear({ titulo: 'a' }).id).toBe(1);
    expect(repo.crear({ titulo: 'b' }).id).toBe(2);
  });

  test('obtiene una tarea y devuelve null si no existe', () => {
    const t = repo.crear({ titulo: 'a' });
    expect(repo.obtener(t.id).titulo).toBe('a');
    expect(repo.obtener(999)).toBeNull();
  });

  test('lista en orden descendente y filtra por estado y prioridad', () => {
    repo.crear({ titulo: 'a', prioridad: 'alta' });
    repo.crear({ titulo: 'b', estado: 'completada' });
    expect(repo.listar().map((t) => t.titulo)).toEqual(['b', 'a']);
    expect(repo.listar({ estado: 'completada' })).toHaveLength(1);
    expect(repo.listar({ prioridad: 'alta' })[0].titulo).toBe('a');
    expect(repo.listar({ estado: 'completada', prioridad: 'alta' })).toHaveLength(0);
  });

  test('actualiza campos y refresca fecha_actualizacion sin tocar fecha_creacion', () => {
    const t = repo.crear({ titulo: 'a' });
    const u = repo.actualizar(t.id, { titulo: 'nuevo', prioridad: 'alta' });
    expect(u).toMatchObject({ titulo: 'nuevo', prioridad: 'alta', estado: 'pendiente' });
    expect(u.fecha_creacion).toBe(t.fecha_creacion);
    expect(u.fecha_actualizacion).not.toBe(t.fecha_actualizacion);
  });

  test('actualizar una tarea inexistente devuelve null', () => {
    expect(repo.actualizar(42, { titulo: 'x' })).toBeNull();
  });

  test('cambia el estado y rechaza estados inválidos', () => {
    const t = repo.crear({ titulo: 'a' });
    expect(repo.cambiarEstado(t.id, 'en_progreso').estado).toBe('en_progreso');
    expect(() => repo.cambiarEstado(t.id, 'inventado')).toThrow('Estado inválido');
  });

  test('la base de datos impide estados inválidos (restricción CHECK)', () => {
    expect(() => repo.crear({ titulo: 'a', estado: 'inventado' })).toThrow();
  });

  test('elimina una tarea existente y reporta si no existía', () => {
    const t = repo.crear({ titulo: 'a' });
    expect(repo.eliminar(t.id)).toBe(true);
    expect(repo.eliminar(t.id)).toBe(false);
    expect(repo.obtener(t.id)).toBeNull();
  });

  test('cuenta tareas por estado incluyendo ceros', () => {
    repo.crear({ titulo: 'a' });
    repo.crear({ titulo: 'b', estado: 'completada' });
    expect(repo.contarPorEstado()).toEqual({ pendiente: 1, en_progreso: 0, completada: 1 });
  });
});
