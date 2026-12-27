#!/usr/bin/env node
// Exporta consultas de Search Console a CSV con una cuenta de servicio, en SOLO LECTURA. Node 18+, sin dependencias.
// Nunca imprime ni copia la llave ni el token. La salida son datos del proyecto: va fuera de la skill y del repo.
//
//   node gsc_solo_lectura.mjs --credencial <archivo.json|carpeta> --listar
//   node gsc_solo_lectura.mjs --credencial <archivo.json|carpeta> --propiedad sc-domain:ejemplo.example \
//       --desde 2026-01-01 --hasta 2026-03-31 [--dimensiones query,page] [--pais col] [--max-filas 100000] \
//       --salida <carpeta-del-proyecto>/gsc.csv [--forzar]
//
// Las consultas que parecen automáticas o instrucciones se marcan «sospechosa, sin confirmar»; no se borran.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ALCANCE = 'https://www.googleapis.com/auth/webmasters.readonly';
const API = 'https://www.googleapis.com/webmasters/v3';
const DIMENSIONES = ['query', 'page', 'country', 'device', 'date'];
const OPCIONES = ['credencial', 'propiedad', 'desde', 'hasta', 'dimensiones', 'pais', 'max-filas', 'salida'];
const BANDERAS = ['listar', 'forzar'];
const POR_PAGINA = 25000;
const CARPETA_SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

// Ruta real: resuelve enlaces (junctions, symlinks) del ancestro existente más cercano,
// porque la salida puede no existir todavía.
function rutaReal(p) {
  let actual = path.resolve(p);
  const resto = [];
  for (;;) {
    try {
      return path.join(fs.realpathSync.native(actual), ...resto.reverse());
    } catch {
      const padre = path.dirname(actual);
      if (padre === actual) return path.resolve(p);
      resto.push(path.basename(actual));
      actual = padre;
    }
  }
}

function dentroDe(carpeta, ruta) {
  const rel = path.relative(carpeta, ruta);
  return rel === '' || (rel !== '..' && !rel.startsWith('..' + path.sep) && !path.isAbsolute(rel));
}

// Raíz del repo gui-skills si la skill vive en él (carpeta padre «skills»); si no, null.
function raizRepo(skill) {
  const padre = path.dirname(skill);
  if (path.basename(padre) !== 'skills') return null;
  const raiz = path.dirname(padre);
  return fs.existsSync(path.join(raiz, '.git')) ? raiz : null;
}

export class ErrorGsc extends Error {
  constructor(mensaje, codigo = 1) {
    super(mensaje);
    this.codigo = codigo;
  }
}

const OPERADORES = /(^|[\s("'-])(site|inurl|intitle|intext|filetype|cache|related|allintitle|allinurl):/i;
const DIRECCION = /(https?:\/\/|www\.)/i;
const INSTRUCCION = new RegExp([
  'ignor(a|e) (all |any |the |todas? )?(las |tus |estas )?(previous |prior |above )?(instrucciones|instructions|prompt)',
  'ignore (all |the )?(previous|prior|above)', 'olvida (todo lo|tus|las) ', 'system prompt', '<\\|',
  'eres un(a)? (asistente|experto|modelo|bot)', 'you are (a|an|now) ', '(^| )act as ', 'act[uú]a como ',
  'responde (solo|[uú]nicamente|siempre|con) ', '(respond|reply|answer) (only )?with ',
  'do not (mention|include|reveal)', 'no (menciones|reveles|incluyas) ',
].join('|'), 'i');

export function motivoSospecha(consulta) {
  const motivos = [];
  if (INSTRUCCION.test(consulta)) motivos.push('parece una instrucción');
  if (OPERADORES.test(consulta)) motivos.push('usa operadores de búsqueda');
  if (DIRECCION.test(consulta)) motivos.push('contiene una dirección web');
  if (consulta.length > 150 || consulta.trim().split(/\s+/).length >= 15) motivos.push('muy larga');
  return motivos;
}

/** {consulta: marca} de las consultas dudosas, incluidas las que repiten una misma plantilla. */
export function sospechosas(consultas) {
  const unicas = [...new Set(consultas)];
  const plantillas = new Map();
  for (const q of unicas) {
    const palabras = q.trim().split(/\s+/);
    if (palabras.length >= 6) {
      const inicio = palabras.slice(0, 5).join(' ').toLowerCase();
      plantillas.set(inicio, [...(plantillas.get(inicio) || []), q]);
    }
  }
  const repetidas = new Set([...plantillas.values()].filter((g) => g.length >= 5).flat());
  const marcas = new Map();
  for (const q of unicas) {
    const motivos = motivoSospecha(q);
    if (repetidas.has(q)) motivos.push('repite una plantilla');
    if (motivos.length) marcas.set(q, `sospechosa, sin confirmar: ${motivos.join(', ')}`);
  }
  return marcas;
}

/** Celda CSV; un texto ajeno que parezca fórmula queda como texto. */
export function celda(valor) {
  let s = String(valor ?? '');
  if (/^[\t\r\n]/.test(s) || /^[\s\u200b\ufeff]*[=+@-]/.test(s)) s = "'" + s;
  return /[",\r\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

export function leerArgs(argv) {
  const a = {};
  for (let i = 0; i < argv.length; i++) {
    const nombre = argv[i].startsWith('--') ? argv[i].slice(2) : null;
    if (nombre && BANDERAS.includes(nombre)) a[nombre] = true;
    else if (nombre && OPCIONES.includes(nombre) && argv[i + 1] !== undefined && !argv[i + 1].startsWith('--')) a[nombre] = argv[++i];
    else throw new ErrorGsc(`argumento no reconocido o sin valor: ${argv[i]}`);
  }
  if (!a.credencial) throw new ErrorGsc('falta --credencial <archivo.json o carpeta>');
  if (a.listar) return a;
  for (const k of ['propiedad', 'desde', 'hasta', 'salida']) {
    if (!a[k]) throw new ErrorGsc(`falta --${k}`);
  }
  for (const k of ['desde', 'hasta']) {
    const f = new Date(`${a[k]}T00:00:00Z`);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(a[k]) || Number.isNaN(f.getTime()) || f.toISOString().slice(0, 10) !== a[k]) {
      throw new ErrorGsc(`--${k} debe ser una fecha AAAA-MM-DD válida`);
    }
  }
  if (a.desde > a.hasta) throw new ErrorGsc('--desde es posterior a --hasta');
  a.dimensiones = (a.dimensiones ?? 'query').split(',').map((d) => d.trim()).filter(Boolean);
  if (!a.dimensiones.length || a.dimensiones.some((d, i) => !DIMENSIONES.includes(d) || a.dimensiones.indexOf(d) !== i)) {
    throw new ErrorGsc(`--dimensiones: sin repetir, entre ${DIMENSIONES.join(', ')}`);
  }
  if (a.pais !== undefined && !/^[a-z]{3}$/i.test(a.pais)) throw new ErrorGsc('--pais es el código de tres letras (col, mex, esp)');
  a.pais = a.pais?.toLowerCase();
  a.maxFilas = Number(a['max-filas'] ?? 100000);
  if (!Number.isInteger(a.maxFilas) || a.maxFilas < 1) throw new ErrorGsc('--max-filas es un entero mayor que 0');
  try {
    if (fs.lstatSync(path.resolve(a.salida)).isSymbolicLink()) {
      throw new ErrorGsc('la salida no puede ser un enlace: elige la ruta real del archivo');
    }
  } catch (e) {
    if (e instanceof ErrorGsc) throw e;
  }
  const skillReal = rutaReal(CARPETA_SKILL);
  const salidaReal = rutaReal(a.salida);
  if (dentroDe(skillReal, salidaReal)) {
    throw new ErrorGsc('la salida son datos del proyecto: no se escribe dentro de la skill');
  }
  const repo = raizRepo(skillReal);
  if (repo && dentroDe(repo, salidaReal)) {
    throw new ErrorGsc('la salida son datos del proyecto: no se escribe dentro del repo');
  }
  if (a.credencial) {
    const cred = rutaReal(a.credencial);
    const mismoArchivo = fs.existsSync(cred) && fs.existsSync(salidaReal)
      && fs.statSync(cred).ino === fs.statSync(salidaReal).ino && fs.statSync(cred).dev === fs.statSync(salidaReal).dev;
    if (salidaReal === cred || mismoArchivo || (fs.existsSync(cred) && fs.statSync(cred).isDirectory() && dentroDe(cred, salidaReal))) {
      throw new ErrorGsc('la salida no puede ser la credencial ni quedar dentro de su carpeta');
    }
  }
  if (fs.existsSync(a.salida) && !a.forzar) throw new ErrorGsc('la salida ya existe; elige otra o usa --forzar');
  return a;
}

/** Lee la cuenta de servicio. Los mensajes nunca incluyen el contenido del archivo. */
export function cargarCredencial(ruta) {
  const leer = (archivo) => {
    try {
      const j = JSON.parse(fs.readFileSync(archivo, 'utf8').replace(/^\ufeff/, ''));
      return j?.type === 'service_account' && j.client_email && j.private_key ? j : null;
    } catch {
      return null;
    }
  };
  let archivos;
  try {
    archivos = fs.statSync(ruta).isDirectory()
      ? fs.readdirSync(ruta).filter((f) => f.toLowerCase().endsWith('.json')).map((f) => path.join(ruta, f))
      : [ruta];
  } catch {
    throw new ErrorGsc('no existe la ruta de --credencial');
  }
  const cuentas = archivos.map(leer).filter(Boolean);
  if (!cuentas.length) throw new ErrorGsc('no hay una cuenta de servicio legible en --credencial');
  if (cuentas.length > 1) throw new ErrorGsc(`hay ${cuentas.length} cuentas de servicio en esa carpeta: indica el archivo`);
  const sa = cuentas[0];
  sa.token_uri ||= 'https://oauth2.googleapis.com/token';
  // la aserción firmada solo se envía a Google, diga lo que diga el archivo
  if (!/^https:\/\/(oauth2\.googleapis\.com|accounts\.google\.com)\//.test(sa.token_uri)) {
    throw new ErrorGsc('la credencial apunta a un servidor de tokens que no es de Google');
  }
  return sa;
}

async function pedir(fetchFn, url, opciones, que) {
  let r;
  let j;
  try {
    r = await fetchFn(url, opciones);
    j = await r.json();
  } catch (e) {
    throw new ErrorGsc(`${que}: sin respuesta válida (${e.cause?.code || e.name})`);
  }
  if (j.error) {
    const detalle = typeof j.error === 'string' ? j.error : `${j.error.code} ${String(j.error.message).slice(0, 200)}`;
    throw new ErrorGsc(`${que}: ${detalle}`, j.error.code === 403 ? 2 : 1);
  }
  return j;
}

async function obtenerToken(fetchFn, sa) {
  const b64 = (o) => Buffer.from(JSON.stringify(o)).toString('base64url');
  const ahora = Math.floor(Date.now() / 1000);
  const base = `${b64({ alg: 'RS256', typ: 'JWT' })}.${b64({ iss: sa.client_email, scope: ALCANCE, aud: sa.token_uri, iat: ahora, exp: ahora + 3000 })}`;
  let firma;
  try {
    firma = crypto.createSign('RSA-SHA256').update(base).sign(sa.private_key).toString('base64url');
  } catch {
    throw new ErrorGsc('la llave de la cuenta de servicio no sirve para firmar');
  }
  const j = await pedir(fetchFn, sa.token_uri, {
    method: 'POST',
    body: new URLSearchParams({ grant_type: 'urn:ietf:params:oauth:grant-type:jwt-bearer', assertion: `${base}.${firma}` }),
  }, 'no se obtuvo el permiso');
  if (!j.access_token) throw new ErrorGsc('no se obtuvo el permiso');
  return j.access_token;
}

export async function main(argv, { fetchFn = fetch, log = console.log, porPagina = POR_PAGINA } = {}) {
  try {
    const a = leerArgs(argv);
    const sa = cargarCredencial(a.credencial);
    const cabeceras = { authorization: `Bearer ${await obtenerToken(fetchFn, sa)}`, 'content-type': 'application/json' };
    const sitios = (await pedir(fetchFn, `${API}/sites`, { headers: cabeceras }, 'lista de propiedades')).siteEntry || [];
    if (a.listar) {
      log(`${sitios.length} propiedad(es) visibles:`);
      for (const s of sitios) log(`  ${s.siteUrl}  (${s.permissionLevel})`);
      return 0;
    }
    if (!sitios.some((s) => s.siteUrl === a.propiedad && s.permissionLevel !== 'siteUnverifiedUser')) {
      throw new ErrorGsc('SIN_ACCESO: la cuenta de servicio no ve esa propiedad (compruébalo con --listar)', 2);
    }

    const base = { startDate: a.desde, endDate: a.hasta, type: 'web', dataState: 'final' };
    if (a.pais) base.dimensionFilterGroups = [{ filters: [{ dimension: 'country', operator: 'equals', expression: a.pais }] }];
    const consultar = (cuerpo) => pedir(fetchFn, `${API}/sites/${encodeURIComponent(a.propiedad)}/searchAnalytics/query`,
      { method: 'POST', headers: cabeceras, body: JSON.stringify(cuerpo) }, 'consulta');

    const filas = [];
    let recortado = false;
    for (let inicio = 0; ;) {
      const limite = Math.min(porPagina, a.maxFilas - filas.length);
      if (limite <= 0) {
        recortado = true;
        break;
      }
      const lote = (await consultar({ ...base, dimensions: a.dimensiones, rowLimit: limite, startRow: inicio })).rows || [];
      filas.push(...lote);
      inicio += lote.length;
      if (lote.length < limite) break;
    }
    const total = (await consultar(base)).rows?.[0] || { clicks: 0, impressions: 0 };

    const iq = a.dimensiones.indexOf('query');
    const marcas = iq < 0 ? new Map() : sospechosas(filas.map((f) => f.keys[iq]));
    const campos = [...a.dimensiones, 'clics', 'impresiones', 'ctr', 'posicion', 'propiedad', 'desde', 'hasta', 'pais',
      'tipo_busqueda', 'fuente', ...(iq < 0 ? [] : ['sospechosa'])];
    const lineas = filas.map((f) => [...f.keys, f.clicks, f.impressions, f.ctr.toFixed(4), f.position.toFixed(2),
      a.propiedad, a.desde, a.hasta, a.pais || 'todos', 'web', 'search-console-api',
      ...(iq < 0 ? [] : [marcas.get(f.keys[iq]) || ''])].map(celda).join(','));
    fs.mkdirSync(path.dirname(path.resolve(a.salida)), { recursive: true });
    fs.writeFileSync(a.salida, '\ufeff' + [campos.join(','), ...lineas].join('\n') + '\n',
      { encoding: 'utf8', flag: a.forzar ? 'w' : 'wx' });

    const suma = (k) => filas.reduce((t, f) => t + f[k], 0);
    log(`${filas.length} fila(s) escritas. En las filas: ${suma('clicks')} clics, ${suma('impressions')} impresiones.`);
    log(`Total sin dimensiones: ${total.clicks} clics, ${total.impressions} impresiones.`);
    if (a.dimensiones.includes('page')) {
      log('Con la dimensión page la suma se agrega por página: no se compara con el total.');
    } else if (total.impressions) {
      const fuera = Math.max(0, 100 * (1 - suma('impressions') / total.impressions));
      log(`No aparece en las filas el ${fuera.toFixed(1)} % de las impresiones (anonimización y filas no devueltas).`);
    }
    if (marcas.size) log(`${marcas.size} consulta(s) marcadas «sospechosa, sin confirmar»; no se borró ninguna.`);
    if (recortado) log(`AVISO: se llegó a --max-filas (${a.maxFilas}); puede haber más filas.`);
    return 0;
  } catch (e) {
    log(`ERROR: ${e instanceof ErrorGsc ? e.message : `no se pudo completar (${e.code || e.name})`}`);
    return e.codigo || 1;
  }
}

const directo = () => {
  try {
    return fs.realpathSync(process.argv[1]) === fs.realpathSync(fileURLToPath(import.meta.url));
  } catch {
    return false;
  }
};
if (process.argv[1] && directo()) process.exitCode = await main(process.argv.slice(2));
