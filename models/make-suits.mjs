#!/usr/bin/env node
// The space suits: node models/make-suits.mjs   (needs ../bloo3D-ray)
// Everybody of flesh and blood in models/cast.json, with their own build, face and hair, in the clothes of `wear-eva`,
// and round the head a globe of soft glass. The robots and the androids need no air and get none.
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
const here = dirname(fileURLToPath(import.meta.url)), ray = join(here, '../../bloo3D-ray/editor')
const { figureFile } = await import(join(ray, 'figure.mjs'))
const { figureOf, wordsOf } = await import(join(ray, 'figures/words.mjs'))

const OWN = ['type', 'blend', 'share', 'shape', 'features', 'femme', 'hair', 'facial', 'glasses', 'makeup', 'earrings', 'turn', 'tilt', 'nod', 'look']
const HEAD = /^(head|nose|eye|iris|lid|brow|mouth|lash|hair|ear|earring|beard|moustache|stubble|glasses|lens)/
const NECK = 0.15, WIDE = 24, HIGH = 16
const each = (pos, f) => { for (let i = 0; i < pos.length; i += 3) f(pos[i], pos[i + 1], pos[i + 2], i) }

function globe(objects) {
  let collar = -Infinity, z = 0
  each(objects.find((o) => o.name === 'outer_collar').mesh.pos, (x, y) => { collar = Math.max(collar, y) })
  const skull = objects.find((o) => o.name === 'head').mesh.pos
  let a = Infinity, b = -Infinity, chin = Infinity
  each(skull, (x, y, q) => { a = Math.min(a, q); b = Math.max(b, q); chin = Math.min(chin, y) })
  z = (a + b) / 2
  for (let r = 0.215; ; r += 0.005) { // as small as the head and its hair allow, standing in the ring of the collar
    const y = collar - 0.01 + Math.sqrt(r * r - NECK * NECK)
    let fits = true
    for (const o of objects) if (HEAD.test(o.name)) each(o.mesh.pos, (px, py, pz) => { if (py > chin && Math.hypot(px, py - y, pz - z) > r - 0.012) fits = false })
    if (fits || r > 0.254) return { y, z, r }
  }
}
function suit(words, name) {
  const own = figureOf(words), eva = figureOf('wear-eva pose-stand')
  const spec = { ...eva, hat: 'none', prop: 'none' }
  for (const k of OWN) if (own[k] !== undefined) spec[k] = own[k]
  spec.colors = { ...eva.colors, skin: own.colors.skin, hair: own.colors.hair, eyes: own.colors.eyes }
  const d = figureFile(wordsOf(spec), { name, rig: true })
  const g = globe(d.objects), rig = d.metadata.rig
  for (const o of d.objects) if (HEAD.test(o.name)) each(o.mesh.pos, (x, y, z, i) => { // long hair is tucked in
    const far = Math.hypot(x, y - g.y, z - g.z), k = (g.r - 0.012) / far
    if (k < 1) { o.mesh.pos[i] = +(x * k).toFixed(4); o.mesh.pos[i + 1] = +(g.y + (y - g.y) * k).toFixed(4); o.mesh.pos[i + 2] = +(g.z + (z - g.z) * k).toFixed(4) }
  })
  const pos = [], faces = []
  for (let i = 0; i <= HIGH; i++) for (let j = 0; j < WIDE; j++) {
    const a = (Math.PI * i) / HIGH, b = (2 * Math.PI * j) / WIDE
    pos.push(...[g.r * Math.sin(a) * Math.sin(b), g.y + g.r * Math.cos(a), g.z + g.r * Math.sin(a) * Math.cos(b)].map((v) => +v.toFixed(4)))
  }
  for (let i = 0; i < HIGH; i++) for (let j = 0; j < WIDE; j++) {
    const q = [i * WIDE + j, (i + 1) * WIDE + j, (i + 1) * WIDE + ((j + 1) % WIDE), i * WIDE + ((j + 1) % WIDE)]
    faces.push(i === 0 ? q.slice(0, 3) : i === HIGH - 1 ? [q[0], q[1], q[3]] : q)
  }
  const n = pos.length / 3, head = rig.joints.findIndex((j) => j.name === 'head')
  if (head < 0) throw Error('no joint for the head: ' + rig.joints.map((j) => j.name))
  d.objects.push({ name: 'helmet', mesh: { pos, faces, mats: ['globe'], faceMats: [0, faces.length] } })
  rig.skin.push({ object: 'helmet', joints: Array(n).fill([head, 0, 0]).flat(), weights: Array(n).fill([1, 0, 0]).flat() })
  d.palette.push({ name: 'globe', color: '#dcecf5', metal: 0, rough: 0.1, alpha: 0.12, emit: 0 })
  return d
}

mkdirSync(join(here, 'cast'), { recursive: true })
for (const f of readdirSync(join(here, 'cast'))) if (f.startsWith('suit.')) rmSync(join(here, 'cast', f))
let n = 0
for (const [id, words] of Object.entries(JSON.parse(readFileSync(join(here, 'cast.json'), 'utf8')))) {
  if (/^(robot|android)\./.test(id)) continue
  const d = suit(words, `suit.${id}`)
  writeFileSync(join(here, 'cast', `suit.${id}.3draft`), JSON.stringify(d))
  n++
}
console.log(`${n} suits`)
