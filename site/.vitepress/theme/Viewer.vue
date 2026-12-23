<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { createEarth, rad } from './earth.js'
import { KINDS, SIZES, useLive, when } from './live.js'

const { live } = useLive()
const cv = ref(), flat = ref(false), layer = ref('clouds'), ground = ref(true), failed = ref(''), busy = ref(true), look = ref('')
let map, detail = 0
const current = computed(() => live.layers.find((l) => l.id === layer.value) ?? live.layers[0])

const LIMIT = Math.PI / 2
function fit() {
  const v = map.view, { w, h } = map.size()
  v.zoom = Math.min(Math.max(v.zoom, 1), 8)
  // keep the flat map covering the screen vertically
  const max = v.flat ? Math.max(0, LIMIT * (1 - h / 2 / map.place().r)) : LIMIT
  v.lat = Math.min(Math.max(v.lat, -max), max)
  v.lon = ((v.lon + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI
  sharpen(); map.draw()
}
function pan(dx, dy) {
  const r = map.place().r
  const k = map.view.flat ? LIMIT / r : 1 / r
  map.view.lon -= dx * k; map.view.lat += dy * k; fit()
}
function zoom(f) { map.view.zoom *= f; fit() }

// Load the big textures only when zoomed in far enough to see the difference.
function sharpen() {
  const need = map.view.zoom > 2.2 && map.maxSize >= 8192 && innerWidth > 800 ? 8192 : innerWidth > 800 ? 4096 : 2048
  if (need > detail) { detail = need; show() }
}
async function show() {
  const l = current.value, all = l.sizes ?? SIZES
  const steps = all.filter((s) => parseInt(s) <= detail).sort((a, b) => parseInt(a) - parseInt(b))
  const pick = steps.length > 1 ? [steps[0], steps.at(-1)] : steps
  const file = ground.value ? l.earth : l.alpha
  busy.value = true; failed.value = ''
  const urls = pick.map((s) => `/images/${s}/${file}`)
  const ok = ground.value ? (map.clear(1), await map.load(0, urls)) : await map.load(1, urls, 2)
  if (file !== (ground.value ? current.value.earth : current.value.alpha)) return
  busy.value = false
  if (!ok) failed.value = "This layer couldn't be loaded. Try again in a few minutes."
}
async function change() {
  if (!map) return
  if (!ground.value) await map.load(0, [BLACK])
  show()
}
const BLACK = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="2" height="1"><rect width="2" height="1" fill="#05070c"/></svg>')
watch([layer, ground], change)
watch(flat, (f) => { if (map) { map.view.flat = f; map.view.zoom = 1; fit() } })

const pts = new Map()
function down(e) { cv.value.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]) }
function move(e) {
  const a = pts.get(e.pointerId); if (!a || !map) return
  const b = [e.clientX, e.clientY]
  if (pts.size === 2) {
    const o = [...pts].find(([id]) => id !== e.pointerId)[1], d = (p) => Math.hypot(p[0] - o[0], p[1] - o[1])
    zoom(d(b) / Math.max(d(a), 1)); pan((b[0] - a[0]) / 2, (b[1] - a[1]) / 2)
  } else pan(b[0] - a[0], b[1] - a[1])
  pts.set(e.pointerId, b)
}
const up = (e) => pts.delete(e.pointerId)
const wheel = (e) => map && zoom(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0015)))
function key(e) {
  if (!map) return
  const f = { ArrowLeft: () => pan(60, 0), ArrowRight: () => pan(-60, 0), ArrowUp: () => pan(0, 60), ArrowDown: () => pan(0, -60), '+': () => zoom(1.3), '=': () => zoom(1.3), '-': () => zoom(1 / 1.3) }[e.key]
  if (f) { e.preventDefault(); f() }
}
const deg = (v, p, n) => `${Math.abs(Math.round(v * 180 / Math.PI))}° ${v >= 0 ? p : n}`

// The list arrives after the page does, so a layer named in the address is picked once it is known.
const asked = ref('')
watch([() => live.layers, asked], ([ls, id]) => { if (id && ls.some((l) => l.id === id)) { layer.value = id; asked.value = '' } })
watch(layer, (id) => history.replaceState(history.state, '', id === 'clouds' ? location.pathname : `?layer=${id}`))

onMounted(() => {
  asked.value = new URLSearchParams(location.search).get('layer') ?? ''
  map = createEarth(cv.value, {
    frame: (w, h, v) => v.flat
      ? { x: w / 2, y: h / 2, r: Math.max(h / 2, w / 4) }
      : { x: w / 2, y: w > 800 ? h / 2 : 64 + Math.min(w * .46, h * .27), r: Math.min(w * .46, h * (w > 800 ? .44 : .27)) },
    onDraw: (v) => { look.value = `${deg(v.lat, 'N', 'S')}, ${deg(v.lon, 'E', 'W')}` }
  })
  if (!map) { failed.value = 'This browser can\'t draw the globe. The images are on the Download page.'; busy.value = false; return }
  Object.assign(map.view, { lon: rad(-30), lat: rad(35) })
  sharpen()
})
onBeforeUnmount(() => map?.destroy())
</script>

<template>
  <div class="viewer">
    <h1 class="sr">Live cloud map</h1>
    <canvas ref="cv" tabindex="0" role="application" aria-label="Cloud map. Drag or use the arrow keys to turn it, plus and minus to zoom."
      @pointerdown="down" @pointermove="move" @pointerup="up" @pointercancel="up" @wheel.prevent="wheel" @keydown="key" />
    <div class="v-ui"><div class="v-info">
      <p class="v-title">{{ current.title }}</p>
      <p v-if="live.layers.length > 1" class="v-desc">{{ current.description }}</p>
      <p v-if="current.kind === 'model'" class="v-kind">{{ KINDS.model }}</p>
      <p v-if="when(current.time)">{{ when(current.time) }}</p>
      <p v-if="failed" role="alert">{{ failed }}</p>
      <p v-else>{{ busy ? 'Loading…' : look }}</p>
    </div>
    <div class="v-bar">
      <label v-if="live.layers.length > 1" class="v-pick"><span class="sr">Layer</span>
        <select v-model="layer"><option v-for="l in live.layers" :key="l.id" :value="l.id">{{ l.title }}</option></select>
      </label>
      <div class="seg" role="group" aria-label="Shape">
        <button :aria-pressed="!flat" @click="flat = false">Globe</button><button :aria-pressed="flat" @click="flat = true">Flat</button>
      </div>
      <div class="seg" role="group" aria-label="Background">
        <button :aria-pressed="ground" @click="ground = true">Over ground</button><button :aria-pressed="!ground" @click="ground = false">No ground</button>
      </div>
      <div class="seg" role="group" aria-label="Zoom">
        <button aria-label="Zoom out" @click="zoom(1 / 1.5)">−</button><button aria-label="Zoom in" @click="zoom(1.5)">+</button>
      </div>
    </div></div>
  </div>
</template>
