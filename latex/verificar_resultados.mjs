// Comprobaciones de la edición de noviembre de 2026. Solo requiere Node.js.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { aggregateBy, applyFilters, filasActivas, totals } from '../dashboard/src/data.js'

const d = JSON.parse(readFileSync(new URL('../dashboard/public/data.json', import.meta.url), 'utf8'))
const { cat_dims: catDims, num_dims: numDims, na_sentinel: naSentinel } = d.meta
const { codebooks, actividad } = d
const campos = [...catDims, ...numDims, 'n', 'part']
const rows = d.rows.map(r => Object.fromEntries(campos.map((k, i) => [k, r[i]])))
const cube = { rows, codebooks, actividad, catDims, numDims, naSentinel }
function seleccionar(filas, criterios) {
  const cat = {}
  for (const [dim, valor] of Object.entries(criterios)) {
    const i = codebooks[dim].indexOf(valor)
    assert.ok(i >= 0, valor)
    cat[dim] = new Set([i])
  }
  return applyFilters(filas, {cat})
}
function comprobar(filas, n, part) {
  const t = totals(filas)
  assert.deepEqual([t.n, t.part], [n, part])
}
const pregrado = filas => seleccionar(filas, {nivel: 'Pregrado'})
const pre = pregrado(rows)
const ing = seleccionar(pre, {facultad: 'Ingeniería'})
const industrial = {programa: 'Ingeniería Industrial'}
assert.equal(d.meta.generado, '2026-11-11')
assert.ok(rows.every(r => r.part >= 0 && r.part <= r.n))
comprobar(rows, 233987, 8036)
comprobar(pre, 140422, 5821)
comprobar(ing, 48991, 1529)
comprobar(seleccionar(pre, {facultad: 'Administración'}), 12008, 1471)
comprobar(seleccionar(pre, industrial), 12702, 734)
comprobar(seleccionar(ing, industrial), 12692, 734)
comprobar(seleccionar(ing, {programa: 'Ingeniería De Sistemas Y Computación'}), 8811, 170)
for (const [programa, n, part] of [
  ['Ingeniería Mecánica', 5886, 146],
  ['Ingeniería Civil', 5625, 118],
  ['Ingeniería Química', 4730, 118],
]) comprobar(seleccionar(ing, {programa}), n, part)
assert.equal(rows.length, 131078)
assert.equal(rows.filter(r => r.n === 1).length, 105131)
for (const t of d.heatmap_fac_estrato) {
  const cruce = seleccionar(pre, {facultad: t.facultad, estrato: t.estrato})
  comprobar(cruce, t.n, t.part)
  assert.ok(Math.abs(totals(cruce).tasa - t.tasa) <= 0.005001)
}
for (const dim of ['facultad', 'genero', 'estrato', 'tipo_admision']) {
  const clasificacion = {facultad:'FACULTAD', genero:'GENERO', estrato:'ESTRATO_SOCIAL', tipo_admision:'TIPO_ADMISION'}
  const tabla = d.comparativo.categoricas.find(r => r.var === clasificacion[dim]).tabla
  for (const x of tabla) comprobar(seleccionar(pre, {[dim]:x.categoria}), x.n, x.n_part)
}
const suma = a => a.reduce((s, r) => s + r.n, 0)
const facultades = aggregateBy(pre, 'facultad', codebooks).sort((a,b) => b.part-a.part)
assert.equal(facultades.slice(0,3).reduce((s,r) => s+r.part, 0), 3848)
assert.equal(suma(d.resultado_mov), 9526)
assert.equal(d.resultado_mov.find(r => r.resultado === 'APROBADO').n, 9054)
const porAnio = anio => filasActivas(cube, new Set([codebooks.anio_mov.indexOf(String(anio))]))
// Consultas del Explorador posteriores al cierre de la serie comparable.
for (const [anio, activos, inicios] of [[2024, 15707, 376], [2025, 16540, 441], [2026, 15200, 456]]) {
  comprobar(pregrado(porAnio(anio)), activos, inicios)
}

const hist = d.historico_tasas
assert.deepEqual([hist.meta.anio_min, hist.meta.anio_max], [2012, 2023])
// La serie publicada agrupa como «Otras» las unidades fuera de las ocho
// principales, antes de separar numerador y denominador.
const principales = new Set(hist.facultad.map(t => t.categoria))
assert.equal(principales.size, 9)
let celdas = 0
for (let anio = 2012; anio <= 2023; anio++) {
  const activas = porAnio(anio)
  for (const dim of hist.meta.dimensiones) {
    const grupos = aggregateBy(activas, dim, codebooks)
    for (const t of hist[dim].filter(t => t.anio === anio)) {
      const g = dim === 'facultad' && t.categoria === 'Otras'
        ? totals(grupos.filter(g => !principales.has(g.label)))
        : grupos.find(g => g.label === t.categoria)
      assert.ok(g, [dim, anio, t.categoria].join(' / '))
      assert.deepEqual([g.part,g.n], [t.num,t.den])
      assert.ok(t.num <= t.den && t.den >= hist.meta.umbral_den)
      assert.ok(Math.abs(g.tasa - t.tasa_pct) <= 0.005001)
      celdas++
    }
  }
  if (![2019,2023].includes(anio)) continue
  const estratos = d.historico.composicion_estrato.filter(t => t.anio === anio)
  assert.equal(suma(estratos.filter(r => Number(r.estrato) <= 3)), 44)
  assert.equal(suma(estratos), anio === 2019 ? 366 : 439)
  assert.equal(suma(d.eventos_modalidad_anio.filter(t => t.anio === anio)), anio === 2019 ? 447 : 585)
  const facultadesAnio = ['Administración', 'Arquitectura Y Diseño', 'Ingeniería', 'Ciencias Sociales']
  const esperados = anio === 2019
    ? [[1433,74], [1680,28], [4498,83], [1310,37]]
    : [[1812,139], [1972,57], [4527,98], [1303,29]]
  const activosPregrado = pregrado(activas)
  facultadesAnio.forEach((facultad, i) =>
    comprobar(seleccionar(activosPregrado, {facultad}), ...esperados[i]))
}
assert.equal(celdas, 350)
console.log('Concordancia verificada. Celdas anuales contrastadas:', celdas)
