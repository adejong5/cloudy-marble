<script setup>
import { computed, onMounted, ref } from 'vue'
import { KINDS, SIZES, bytes, useLive, when } from './live.js'

const props = defineProps({ all: Boolean })
const { live } = useLive()
const id = ref('clouds')
const options = computed(() => [
  ...live.layers,
  ...(live.ground ? [{ id: 'ground', title: 'Ground only', description: 'The Earth beneath the clouds, from recent cloud-free satellite views, with current snow and sea ice.', time: live.ground.time, plain: live.ground.file, sizes: live.ground.sizes }] : [])
])
const l = computed(() => options.value.find((x) => x.id === id.value) ?? options.value[0])
const kinds = computed(() => [
  ['On black', l.value.id !== 'ground' && l.value.plain],
  ['Image', l.value.id === 'ground' && l.value.plain],
  ['Transparent', l.value.alpha],
  ['Over ground', l.value.earth]
].filter(([, f]) => f))
const px = (s) => s.replace('x', ' × ')
onMounted(() => { if (props.all) id.value = new URLSearchParams(location.search).get('layer') ?? 'clouds' })
</script>

<template>
  <div class="dl">
    <template v-if="all">
      <label class="dl-pick"><span>Layer</span>
        <select v-model="id"><option v-for="o in options" :key="o.id" :value="o.id">{{ o.title }}</option></select>
      </label>
      <div class="dl-about" aria-live="polite">
        <p>{{ l.description }}</p>
        <p v-if="l.kind || l.time" class="dl-meta">
          <template v-if="l.kind">{{ KINDS[l.kind] }}. </template><template v-if="when(l.time)">{{ when(l.time) }}. </template><template v-if="l.source">Source: {{ l.source }}.</template>
        </p>
      </div>
    </template>
    <div class="dl-scroll">
      <table>
        <thead><tr><th scope="col">Pixels</th><th v-for="[k, f] in kinds" :key="f" scope="col">{{ k }}</th></tr></thead>
        <tbody>
          <tr v-for="s in SIZES.filter((s) => l.sizes.includes(s))" :key="s">
            <th scope="row">{{ px(s) }}</th>
            <td v-for="[k, f] in kinds" :key="f">
              <a :href="`/images/${s}/${f}`" :aria-label="`${l.title}, ${k.toLowerCase()}, ${px(s)}`" target="_blank">{{ f.split('.').pop().toUpperCase() }}</a>
              <small>{{ bytes(live.files[s]?.[f]) }}</small>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
