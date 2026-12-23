// What the pipeline last published: image times, extra layers and file sizes.
import { computed, onMounted, reactive } from 'vue'

export const SIZES = ['8192x4096', '4096x2048', '2048x1024', '1024x512']
const CLOUDS = {
  id: 'clouds', title: 'Clouds', description: 'Infrared cloud cover, day and night, with real polar passes over both poles.',
  kind: 'measured', plain: 'clouds.jpg', alpha: 'clouds-alpha.png', earth: 'earth.jpg', sizes: SIZES
}
// How each layer's numbers came about. Forecast fields must never pass for observations.
export const KINDS = { measured: 'Measured by satellite', model: 'Forecast model, not a measurement', calculated: 'Calculated' }

const live = reactive({ state: 'loading', status: null, files: {}, layers: [CLOUDS], ground: null })
let started = false

const json = async (name) => {
  const r = await fetch(`/images/${name}`, { cache: 'no-cache' })
  if (!r.ok) throw new Error(`${name}: ${r.status}`)
  return r.json()
}

async function load() {
  try {
    live.status = await json('status.json')
    live.state = 'ready'
  } catch { live.state = 'missing' }
  live.files = await json('files.json').catch(() => ({}))
  const more = await json('layers.json').catch(() => ({}))
  const listed = more.layers ?? []
  live.layers = [{ ...listed.find((l) => l.id === 'clouds'), ...CLOUDS, time: live.status?.geostationary_time }, ...listed.filter((l) => l.id !== 'clouds')]
  live.ground = more.ground ?? null
}

// some layers are dated to a day, others to the minute
export const when = (t) => /^\d{4}-\d\d-\d\d$/.test(t) ? new Date(t).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }) : t && !isNaN(new Date(t)) ? utc(t) : ''

const fmt = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit', timeZone: 'UTC' })
export const utc = (iso) => {
  const p = Object.fromEntries(fmt.formatToParts(new Date(iso)).map((x) => [x.type, x.value]))
  return `${p.hour}:${p.minute} UTC, ${p.day} ${p.month} ${p.year}`
}
export const bytes = (n) => !n ? '' : n < 1e6 ? `${Math.round(n / 1e3)} KB` : `${(n / 1e6).toFixed(1)} MB`
export const hours = (n) => { const r = Math.round(n * 10) / 10; return `${r} ${r === 1 ? 'hour' : 'hours'}` }

export function useLive() {
  onMounted(() => { if (!started) { started = true; load() } })
  const time = computed(() => live.status ? utc(live.status.geostationary_time) : '')
  // a refresh every 3 hours, plus the time it takes, should never leave the map this old
  const late = computed(() => live.status && Date.now() - new Date(live.status.geostationary_time) > 8 * 3600e3)
  return { live, time, late }
}
