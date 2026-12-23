<script setup>
import { computed } from 'vue'
import { hours, useLive, utc } from './live.js'
const { live, time, late } = useLive()
const rows = computed(() => {
  const s = live.status
  return s && [
    ['Main image taken', time.value],
    ['Newest polar pass', utc(s.newest_polar_pass)],
    ['Polar passes used', `${s.passes_north} north, ${s.passes_south} south`],
    ['Polar imagery behind the main image', `${hours(s.polar_hours_behind_mean)} on average, ${hours(s.polar_hours_behind_max)} at most`],
    ['Filled in from surrounding cloud', `${s.filled_area_pct.toFixed(3)}% of the globe`],
    ['Left empty', s.left_empty ? `${s.left_empty} pixels` : 'Nothing']
  ]
})
</script>

<template>
  <div class="status" aria-live="polite">
    <p v-if="live.state === 'loading'">Checking the latest map…</p>
    <p v-else-if="live.state === 'missing'">The status of the latest map couldn't be loaded. Try again in a few minutes.</p>
    <template v-else>
      <p class="status-head">{{ late ? 'The next refresh is running late' : 'The map is up to date' }}</p>
      <dl><div v-for="[k, v] in rows" :key="k"><dt>{{ k }}</dt><dd>{{ v }}</dd></div></dl>
    </template>
  </div>
</template>
