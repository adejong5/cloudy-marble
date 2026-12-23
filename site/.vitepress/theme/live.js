// What the pipeline last published: image times, extra layers and file sizes.
import { computed, onMounted, reactive } from 'vue'

export const SIZES = ['8192x4096', '4096x2048', '2048x1024', '1024x512']
const CORE = [
  { id: 'clouds', title: 'Clouds', description: 'White cloud on black, or white with real transparency.', plain: 'clouds.jpg', alpha: 'clouds-alpha.png', earth: 'earth.jpg', sizes: SIZES }
]

const live = reactive({ state: 'loading', status: null, files: {}, layers: CORE })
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
  // layers.json only exists once the pipeline makes more than clouds
  const extra = await json('layers.json').catch(() => [])
  if (Array.isArray(extra)) live.layers = [...CORE, ...extra.filter((l) => l.id !== 'clouds' && l.alpha && l.earth)]
}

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
