const { openDatabase } = require('../../backend/db');
const { createTaskRepository } = require('../../backend/repository');

describe('Búsqueda de tareas por título (HU-09)', () => {
  let db;
  let repo;
  beforeEach(() => {
    db = openDatabase(':memory:');
    repo = createTaskRepository(db);
    repo.crear({ titulo: 'Configurar el pipeline' });
    repo.crear({ titulo: 'Escribir pruebas' });
    repo.crear({ titulo: 'Descuento 100%' });
  });
  afterEach(() => db.close());

  test('devuelve solo las tareas cuyo título coincide, sin distinguir mayúsculas', () => {
    expect(repo.listar({ q: 'PIPELINE' }).map((t) => t.titulo)).toEqual(['Configurar el pipeline']);
  });
  test('devuelve lista vacía si no hay coincidencias', () => {
    expect(repo.listar({ q: 'inexistente' })).toEqual([]);
  });
  test('trata % y _ como texto literal', () => {
    expect(repo.listar({ q: '%' }).map((t) => t.titulo)).toEqual(['Descuento 100%']);
    expect(repo.listar({ q: '_' })).toEqual([]);
  });
  test('se combina con el filtro por estado', () => {
    expect(repo.listar({ q: 'pruebas', estado: 'completada' })).toEqual([]);
  });
});
