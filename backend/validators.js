'use strict';

const ESTADOS = ['pendiente', 'en_progreso', 'completada'];
const PRIORIDADES = ['baja', 'media', 'alta'];
const TITULO_MAX = 120;
const DESCRIPCION_MAX = 500;

function validarTitulo(valor, errores) {
  if (typeof valor !== 'string' || valor.trim() === '') {
    errores.push('El título es obligatorio');
    return undefined;
  }
  const titulo = valor.trim();
  if (titulo.length > TITULO_MAX) errores.push(`El título no puede superar ${TITULO_MAX} caracteres`);
  return titulo;
}

function validarDescripcion(valor, errores) {
  if (typeof valor !== 'string') {
    errores.push('La descripción debe ser texto');
    return undefined;
  }
  const descripcion = valor.trim();
  if (descripcion.length > DESCRIPCION_MAX) {
    errores.push(`La descripción no puede superar ${DESCRIPCION_MAX} caracteres`);
  }
  return descripcion;
}

function validarEnumerado(valor, permitidos, nombre, errores) {
  if (!permitidos.includes(valor)) {
    errores.push(`${nombre} inválido: debe ser uno de ${permitidos.join(', ')}`);
    return undefined;
  }
  return valor;
}

function esObjeto(body) {
  return body !== null && typeof body === 'object' && !Array.isArray(body);
}

/** Valida el cuerpo de una creación. Devuelve { valido, errores, valor }. */
function validarCreacion(body) {
  const errores = [];
  if (!esObjeto(body)) return { valido: false, errores: ['El cuerpo de la solicitud debe ser un objeto JSON'], valor: null };
  const valor = { titulo: validarTitulo(body.titulo, errores), descripcion: '', estado: 'pendiente', prioridad: 'media' };
  if (body.descripcion !== undefined) valor.descripcion = validarDescripcion(body.descripcion, errores);
  if (body.estado !== undefined) valor.estado = validarEnumerado(body.estado, ESTADOS, 'Estado', errores);
  if (body.prioridad !== undefined) valor.prioridad = validarEnumerado(body.prioridad, PRIORIDADES, 'Prioridad', errores);
  return { valido: errores.length === 0, errores, valor: errores.length === 0 ? valor : null };
}

/** Valida una actualización parcial: solo se revisan los campos enviados (al menos uno). */
function validarActualizacion(body) {
  const errores = [];
  if (!esObjeto(body)) return { valido: false, errores: ['El cuerpo de la solicitud debe ser un objeto JSON'], valor: null };
  const valor = {};
  if (body.titulo !== undefined) valor.titulo = validarTitulo(body.titulo, errores);
  if (body.descripcion !== undefined) valor.descripcion = validarDescripcion(body.descripcion, errores);
  if (body.estado !== undefined) valor.estado = validarEnumerado(body.estado, ESTADOS, 'Estado', errores);
  if (body.prioridad !== undefined) valor.prioridad = validarEnumerado(body.prioridad, PRIORIDADES, 'Prioridad', errores);
  if (Object.keys(valor).length === 0 && errores.length === 0) {
    errores.push('Debe enviar al menos un campo a actualizar: titulo, descripcion, estado o prioridad');
  }
  return { valido: errores.length === 0, errores, valor: errores.length === 0 ? valor : null };
}

/** Valida el cuerpo de un cambio de estado. */
function validarCambioEstado(body) {
  const errores = [];
  if (!esObjeto(body)) return { valido: false, errores: ['El cuerpo de la solicitud debe ser un objeto JSON'], valor: null };
  const estado = validarEnumerado(body.estado, ESTADOS, 'Estado', errores);
  return { valido: errores.length === 0, errores, valor: errores.length === 0 ? { estado } : null };
}

/** Convierte el parámetro :id en entero positivo, o null si no es válido. */
function parsearId(texto) {
  return /^[1-9]\d*$/.test(String(texto)) ? Number(texto) : null;
}

module.exports = {
  ESTADOS, PRIORIDADES, TITULO_MAX, DESCRIPCION_MAX,
  validarCreacion, validarActualizacion, validarCambioEstado, parsearId,
};
