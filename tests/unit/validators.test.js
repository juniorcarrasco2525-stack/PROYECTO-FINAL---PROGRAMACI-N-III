const {
  validarCreacion, validarActualizacion, validarCambioEstado, parsearId, TITULO_MAX, DESCRIPCION_MAX,
} = require('../../backend/validators');

describe('Validación de creación de tareas', () => {
  test('acepta una tarea mínima y aplica valores por defecto', () => {
    const r = validarCreacion({ titulo: '  Configurar pipeline  ' });
    expect(r.valido).toBe(true);
    expect(r.valor).toEqual({ titulo: 'Configurar pipeline', descripcion: '', estado: 'pendiente', prioridad: 'media' });
  });

  test('rechaza título vacío, ausente o que no es texto', () => {
    expect(validarCreacion({}).valido).toBe(false);
    expect(validarCreacion({ titulo: '   ' }).valido).toBe(false);
    expect(validarCreacion({ titulo: 42 }).errores).toContain('El título es obligatorio');
  });

  test('rechaza título y descripción demasiado largos', () => {
    expect(validarCreacion({ titulo: 'x'.repeat(TITULO_MAX + 1) }).valido).toBe(false);
    expect(validarCreacion({ titulo: 'ok', descripcion: 'x'.repeat(DESCRIPCION_MAX + 1) }).valido).toBe(false);
  });

  test('rechaza estado y prioridad fuera del catálogo', () => {
    const r = validarCreacion({ titulo: 'ok', estado: 'hecha', prioridad: 'urgente' });
    expect(r.valido).toBe(false);
    expect(r.errores).toHaveLength(2);
  });

  test('rechaza cuerpos que no son objetos', () => {
    expect(validarCreacion(null).valido).toBe(false);
    expect(validarCreacion([]).valido).toBe(false);
    expect(validarCreacion('texto').valido).toBe(false);
  });
});

describe('Validación de actualización de tareas', () => {
  test('acepta una actualización parcial', () => {
    const r = validarActualizacion({ prioridad: 'alta' });
    expect(r.valido).toBe(true);
    expect(r.valor).toEqual({ prioridad: 'alta' });
  });

  test('exige al menos un campo', () => {
    expect(validarActualizacion({}).valido).toBe(false);
  });

  test('valida cada campo enviado', () => {
    expect(validarActualizacion({ titulo: '' }).valido).toBe(false);
    expect(validarActualizacion({ estado: 'otro' }).valido).toBe(false);
  });
});

describe('Validación de estados', () => {
  test.each(['pendiente', 'en_progreso', 'completada'])('acepta el estado %s', (estado) => {
    expect(validarCambioEstado({ estado }).valido).toBe(true);
  });

  test('rechaza estados inexistentes o ausentes', () => {
    expect(validarCambioEstado({ estado: 'cancelada' }).valido).toBe(false);
    expect(validarCambioEstado({}).valido).toBe(false);
  });
});

describe('Validación de identificadores', () => {
  test('acepta enteros positivos', () => {
    expect(parsearId('7')).toBe(7);
  });

  test.each(['0', '-1', 'abc', '1.5', '', '1e3'])('rechaza %p', (valor) => {
    expect(parsearId(valor)).toBeNull();
  });
});
