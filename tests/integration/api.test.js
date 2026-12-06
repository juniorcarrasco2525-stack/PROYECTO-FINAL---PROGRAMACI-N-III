process.env.NODE_ENV = 'test';

const fs = require('fs');
const os = require('os');
const path = require('path');
const request = require('supertest');
const { createApp } = require('../../backend/app');
const { openDatabase } = require('../../backend/db');

describe('API de tareas (integración con SQLite)', () => {
  let db;
  let app;

  beforeEach(() => {
    db = openDatabase(':memory:');
    app = createApp({ db });
  });
  afterEach(() => db.close());

  const crear = (datos = {}) => request(app).post('/api/tareas').send({ titulo: 'Tarea de prueba', ...datos });

  describe('POST /api/tareas', () => {
    test('crea una tarea y devuelve 201 con fecha de creación', async () => {
      const r = await crear({ descripcion: 'detalle', prioridad: 'alta' });
      expect(r.status).toBe(201);
      expect(r.body).toMatchObject({ id: 1, titulo: 'Tarea de prueba', estado: 'pendiente', prioridad: 'alta' });
      expect(new Date(r.body.fecha_creacion).toString()).not.toBe('Invalid Date');
    });

    test('devuelve 400 con detalles si los datos son inválidos', async () => {
      const r = await request(app).post('/api/tareas').send({ titulo: '', prioridad: 'urgente' });
      expect(r.status).toBe(400);
      expect(r.body.detalles.length).toBeGreaterThanOrEqual(2);
    });

    test('devuelve 400 si el JSON está malformado', async () => {
      const r = await request(app).post('/api/tareas').set('Content-Type', 'application/json').send('{"titulo": ');
      expect(r.status).toBe(400);
      expect(r.body.error).toBe('JSON malformado');
    });
  });

  describe('GET /api/tareas', () => {
    test('lista vacía al inicio', async () => {
      const r = await request(app).get('/api/tareas');
      expect(r.status).toBe(200);
      expect(r.body).toEqual([]);
    });

    test('lista y filtra por estado y prioridad', async () => {
      await crear({ titulo: 'a', prioridad: 'alta' });
      await crear({ titulo: 'b', estado: 'completada' });
      expect((await request(app).get('/api/tareas')).body).toHaveLength(2);
      expect((await request(app).get('/api/tareas?estado=completada')).body.map((t) => t.titulo)).toEqual(['b']);
      expect((await request(app).get('/api/tareas?prioridad=alta')).body.map((t) => t.titulo)).toEqual(['a']);
    });

    test('rechaza filtros inválidos con 400', async () => {
      expect((await request(app).get('/api/tareas?estado=xx')).status).toBe(400);
      expect((await request(app).get('/api/tareas?prioridad=xx')).status).toBe(400);
    });
  });

  describe('GET /api/tareas/:id', () => {
    test('devuelve una tarea existente', async () => {
      await crear();
      const r = await request(app).get('/api/tareas/1');
      expect(r.status).toBe(200);
      expect(r.body.titulo).toBe('Tarea de prueba');
    });

    test('404 si no existe y 400 si el id es inválido', async () => {
      expect((await request(app).get('/api/tareas/99')).status).toBe(404);
      expect((await request(app).get('/api/tareas/abc')).status).toBe(400);
    });
  });

  describe('PUT /api/tareas/:id', () => {
    test('edita una tarea', async () => {
      await crear();
      const r = await request(app).put('/api/tareas/1').send({ titulo: 'Editada', prioridad: 'baja' });
      expect(r.status).toBe(200);
      expect(r.body).toMatchObject({ titulo: 'Editada', prioridad: 'baja' });
    });

    test('404 si no existe, 400 si los datos son inválidos', async () => {
      expect((await request(app).put('/api/tareas/99').send({ titulo: 'x' })).status).toBe(404);
      await crear();
      expect((await request(app).put('/api/tareas/1').send({})).status).toBe(400);
      expect((await request(app).put('/api/tareas/1').send({ estado: 'otro' })).status).toBe(400);
    });
  });

  describe('PATCH /api/tareas/:id/estado', () => {
    test('cambia el estado de la tarea', async () => {
      await crear();
      const r = await request(app).patch('/api/tareas/1/estado').send({ estado: 'completada' });
      expect(r.status).toBe(200);
      expect(r.body.estado).toBe('completada');
    });

    test('rechaza estados inválidos y tareas inexistentes', async () => {
      await crear();
      expect((await request(app).patch('/api/tareas/1/estado').send({ estado: 'otro' })).status).toBe(400);
      expect((await request(app).patch('/api/tareas/99/estado').send({ estado: 'completada' })).status).toBe(404);
    });
  });

  describe('DELETE /api/tareas/:id', () => {
    test('elimina una tarea y devuelve 204', async () => {
      await crear();
      expect((await request(app).delete('/api/tareas/1')).status).toBe(204);
      expect((await request(app).get('/api/tareas/1')).status).toBe(404);
    });

    test('404 si no existe y 400 si el id es inválido', async () => {
      expect((await request(app).delete('/api/tareas/99')).status).toBe(404);
      expect((await request(app).delete('/api/tareas/0')).status).toBe(400);
    });
  });

  describe('Manejo de errores generales', () => {
    test('rutas /api desconocidas devuelven 404 JSON', async () => {
      const r = await request(app).get('/api/no-existe');
      expect(r.status).toBe(404);
      expect(r.body.error).toBe('Ruta no encontrada');
    });

    test('un fallo de la base de datos produce 500 y se contabiliza en las métricas', async () => {
      await crear();
      db.exec('DROP TABLE tareas');
      const r = await request(app).get('/api/tareas');
      expect(r.status).toBe(500);
      expect(r.body.error).toBe('Error interno del servidor');
      const m = await request(app).get('/metrics');
      expect(m.text).toMatch(/http_errors_total\{[^}]*status="500"[^}]*\} 1/);
    });
  });

  describe('Salud y métricas', () => {
    test('GET /health informa que la base de datos responde', async () => {
      const r = await request(app).get('/health');
      expect(r.status).toBe(200);
      expect(r.body).toMatchObject({ estado: 'ok', baseDeDatos: 'ok' });
    });

    test('GET /health devuelve 503 si la base de datos está cerrada', async () => {
      db.close();
      const r = await request(app).get('/health');
      expect(r.status).toBe(503);
      db = openDatabase(':memory:'); // para que afterEach pueda cerrar sin error
    });

    test('GET /metrics expone métricas en formato Prometheus', async () => {
      await crear();
      await request(app).get('/api/tareas/99');
      const r = await request(app).get('/metrics');
      expect(r.status).toBe(200);
      expect(r.headers['content-type']).toMatch(/text\/plain/);
      expect(r.text).toMatch(/http_requests_total\{[^}]*route="\/api\/tareas"[^}]*status="201"[^}]*\} 1/);
      expect(r.text).toMatch(/http_requests_total\{[^}]*status="404"[^}]*\} 1/);
      expect(r.text).toContain('http_request_duration_seconds_bucket');
      expect(r.text).toContain('tareas_total{estado="pendiente"} 1');
      expect(r.text).toContain('process_cpu_user_seconds_total');
    });
  });

  describe('Persistencia en archivo SQLite', () => {
    test('los datos sobreviven al cerrar y reabrir la base de datos', async () => {
      const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'tareas-'));
      const archivo = path.join(dir, 'prueba.db');
      try {
        const db1 = openDatabase(archivo);
        const app1 = createApp({ db: db1 });
        await request(app1).post('/api/tareas').send({ titulo: 'Persistente' });
        db1.close();

        const db2 = openDatabase(archivo);
        const app2 = createApp({ db: db2 });
        const r = await request(app2).get('/api/tareas');
        expect(r.body.map((t) => t.titulo)).toEqual(['Persistente']);
        db2.close();
      } finally {
        fs.rmSync(dir, { recursive: true, force: true });
      }
    });
  });
});
