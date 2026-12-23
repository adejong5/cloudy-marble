<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { createEarth, rad, still, sunAt } from './earth.js'
import { useLive } from './live.js'
import Downloads from './Downloads.vue'

const { live, time, late } = useLive()
const hero = ref(), pole = ref()
const spinning = ref(true), noGL = ref(false), noMap = ref(false)
const side = ref('north'), split = ref(50)
let globe, poles, nearPoles
const LIFT = 4 * 12 / 6371   // in Earth radii: 4 times the height of real storm tops, about 12 km, so that it shows

// Spacecraft and positions as listed for NOAA's mosaic; see /docs/sources
const craft = [
  ['GOES-18', '137.2° W', 'Pacific and western Americas'],
  ['GOES-19', '75° W', 'Americas and western Atlantic'],
  ['Meteosat-10', '0°', 'Europe and Africa'],
  ['Meteosat-9', '45.5° E', 'Indian Ocean'],
  ['Himawari-9', '140.7° E', 'Asia and Oceania'],
  ['NOAA-20', 'Polar orbit', 'Both poles'],
  ['NOAA-21', 'Polar orbit', 'Both poles']
]

function toggleSpin() {
  spinning.value = !spinning.value
  globe.view.spin = spinning.value ? 2 : 0; globe.draw()
}
function drag(e) {
  if (!globe || e.button) return
  const el = e.currentTarget, r = globe.place().r; let x = e.clientX
  el.setPointerCapture(e.pointerId); globe.view.spin = 0
  const move = (m) => { globe.view.lon -= (m.clientX - x) / r; x = m.clientX; globe.draw() }
  const up = () => { el.removeEventListener('pointermove', move); globe.view.spin = spinning.value ? 2 : 0; globe.draw() }
  el.addEventListener('pointermove', move)
  el.addEventListener('lostpointercapture', up, { once: true })
}
function setSplit() { if (poles) { poles.view.split = split.value / 100; poles.draw() } }
function setSide(s) {
  side.value = s
  if (poles) { poles.view.lat = rad(s === 'north' ? 90 : -90); poles.view.lon = rad(s === 'north' ? -30 : 0); poles.draw() }
}

onMounted(async () => {
  const wide = innerWidth > 800
  globe = createEarth(hero.value, {
    frame: (w, h) => w > 800
      ? { x: w * .76, y: h * .56, r: Math.min(h * .62, w * .42) }
      : { x: w * .6, y: h * .31, r: Math.min(w * .72, h * .34) }
  })
  if (!globe) { noGL.value = true; return }
  globe.view.lat = rad(24)
  spinning.value = !still(); globe.view.spin = spinning.value ? 2 : 0
  const maps = (f) => [`/images/1024x512/${f}`, `/images/${wide ? '4096x2048' : '2048x1024'}/${f}`]
  watch(() => live.state, async (state) => {
    if (state === 'loading') return
    // Face the line between day and night at the map's time, so sunlit clouds and city lights both show.
    globe.view.sun = sunAt(new Date(live.status?.geostationary_time ?? Date.now()))
    globe.view.lon = globe.view.sun.lon + rad(62)
    // clouds on their own shell above the ground, with night and city lights drawn by the globe itself
    globe.view.lift = LIFT
    globe.load(2, ['/images/2048x1024/city-lights-alpha.png'], 2)
    const got = await Promise.all([globe.load(0, maps('ground.jpg')), globe.load(1, maps('clouds.jpg'))])
    if (got.every(Boolean)) return
    // without both, use a flat picture that has everything in it, or at least the clouds
    globe.view.lift = 0; globe.clear(1)
    noMap.value = !(await globe.load(0, maps('day-night-lights-earth.jpg')) || await globe.load(0, maps('earth.jpg')))
  }, { immediate: true })

  // the polar view is a second download, so wait until someone scrolls towards it
  nearPoles = new IntersectionObserver(([e]) => {
    if (!e.isIntersecting) return
    nearPoles.disconnect()
    poles = createEarth(pole.value, { frame: (w, h) => ({ x: w / 2, y: h / 2, r: Math.max(w * .62, h * .8) }) })
    setSide('north'); setSplit()
    poles.load(0, ['/ground.jpg'])
    poles.load(1, wide ? ['/images/1024x512/clouds.jpg', '/images/4096x2048/clouds.jpg'] : ['/images/2048x1024/clouds.jpg'])
  }, { rootMargin: '600px' })
  nearPoles.observe(pole.value)
})
onBeforeUnmount(() => { nearPoles?.disconnect(); globe?.destroy(); poles?.destroy() })
</script>

<template>
  <div class="home">
    <section class="hero">
      <img v-if="noGL" class="hero-flat" src="/images/2048x1024/earth.jpg" alt="">
      <canvas v-else ref="hero" role="img" aria-label="Globe showing the current clouds, with city lights on the night side" @pointerdown="drag" />
      <div class="hero-shade" aria-hidden="true" />
      <div class="hero-copy">
        <h1>Clouds,<br>pole<br>to pole</h1>
        <p class="lede">A cloud map of the whole planet from seven satellites, rebuilt every three hours. No mirrored poles.</p>
        <div class="acts">
          <a class="btn solid" href="/map">Open the map</a>
          <a class="btn" href="/download">Download</a>
        </div>
      </div>
      <p class="hero-time" aria-live="polite">
        <template v-if="noMap || live.state === 'missing'">The latest map couldn't be loaded. Try again in a few minutes.</template>
        <template v-else-if="time">Satellite images from {{ time }}<template v-if="late">. The next refresh is running late.</template></template>
      </p>
      <button v-if="!noGL" class="spin" @click="toggleSpin">{{ spinning ? 'Stop rotation' : 'Rotate' }}</button>
    </section>

    <section v-if="!noGL" class="poles" aria-labelledby="poles-h">
      <div class="poles-head">
        <h2 id="poles-h">The poles<br>are real</h2>
        <div>
          <p>Weather satellites over the equator can't see the top and bottom of the world. A common fix is to mirror the clouds from lower latitudes. We use what NOAA-20 and NOAA-21 saw as they flew over.</p>
          <div class="seg" role="group" aria-label="Pole">
            <button :aria-pressed="side === 'north'" @click="setSide('north')">North Pole</button>
            <button :aria-pressed="side === 'south'" @click="setSide('south')">South Pole</button>
          </div>
        </div>
      </div>
      <div class="poles-view" :style="{ '--s': split + '%' }">
        <canvas ref="pole" role="img" :aria-label="`Clouds over the ${side} pole, mirrored on the left and real on the right`" />
        <span class="tag left">Mirrored</span><span class="tag right">Real passes</span>
        <i class="line" aria-hidden="true" />
        <input v-model.number="split" type="range" min="0" max="100" step="0.5" aria-label="Compare mirrored and real clouds" @input="setSplit">
      </div>
      <p class="note">Both sides show the latest clouds over a plain Blue Marble, without snow or sea ice so the clouds stand out. The left side copies them across 67.5° latitude to show what mirroring does.</p>
    </section>

    <section class="bands" aria-labelledby="bands-h">
      <div class="bands-view">
        <img src="/images/4096x2048/earth.jpg" srcset="/images/2048x1024/earth.jpg 2048w, /images/4096x2048/earth.jpg 4096w" sizes="max(100vw, 140svh)" loading="lazy" alt="The current map of Earth, laid flat">
        <div class="band" style="top:0;height:13.89%"><span>NOAA-20 and 21, orbiting pole to pole</span></div>
        <div class="band mix" style="top:13.89%;height:5.56%"><span>Blended, 55° to 65°</span></div>
        <div class="band mix" style="top:80.55%;height:5.56%"><span>Blended, 55° to 65°</span></div>
        <div class="band" style="top:86.11%;height:13.89%"><span>NOAA-20 and 21, orbiting pole to pole</span></div>
        <div class="bands-copy">
          <h2 id="bands-h">One sky,<br>no seams</h2>
          <p>Five satellites parked over the equator cover the middle. Two polar orbiters cover the ends. Between 55° and 65° one fades into the other, matched in brightness.</p>
          <a class="btn" href="/docs/blending">How the blend works</a>
        </div>
      </div>
    </section>

    <section v-if="live.layers.length > 1" class="more" aria-labelledby="more-h">
      <div class="more-head">
        <h2 id="more-h">More than clouds</h2>
        <p>Every layer comes as a transparent map and over real ground. Dust, smoke, haze, sea salt and fine particles come from a forecast model. The rest are measured or calculated.</p>
      </div>
      <div class="tiles">
        <a v-for="l in live.layers.slice(1)" :key="l.id" :href="`/map?layer=${l.id}`">
          <img :src="`/images/${l.sizes.at(-1)}/${l.earth}`" alt="" loading="lazy" width="1024" height="512">
          <b>{{ l.title }}</b><span v-if="l.kind === 'model'">Forecast model</span>
        </a>
      </div>
    </section>

    <section class="craft" aria-labelledby="craft-h">
      <h2 id="craft-h">Seven satellites</h2>
      <ul>
        <li v-for="[name, where, what] in craft" :key="name"><b>{{ name }}</b><span>{{ where }}</span><span>{{ what }}</span></li>
      </ul>
      <a class="btn" href="/docs/sources">Where the data comes from</a>
    </section>

    <section class="get" aria-labelledby="get-h">
      <h2 id="get-h">Take the map</h2>
      <p class="lede">Every file keeps the same address and is replaced at each refresh, so a link you use once stays current.</p>
      <Downloads />
      <div class="acts"><a v-if="live.layers.length > 1" class="btn" href="/download">All layers</a><a class="btn" href="/docs/use">Use it in Three.js, Blender or QGIS</a></div>
    </section>

    <footer class="foot">
      <p>Built from public NOAA, NASA and ESA data. Not affiliated with or endorsed by any of them.</p>
      <nav aria-label="Footer"><a href="/docs/">Docs</a><a href="/docs/status">Status</a><a href="/docs/credits">Credits</a><a href="https://github.com/adejong5/cloudy-marble">GitHub</a></nav>
    </footer>
  </div>
</template>
