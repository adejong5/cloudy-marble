<script setup>
import { SIZES, bytes, useLive } from './live.js'
const { live } = useLive()
const kinds = (l) => [
  l.plain && ['On black', l.plain],
  ['Transparent', l.alpha],
  ['Over ground', l.earth]
].filter(Boolean)
const has = (l, s) => (l.sizes ?? SIZES).includes(s)
const px = (s) => s.replace('x', ' × ')
</script>

<template>
  <div class="dl">
    <div v-for="l in live.layers" :key="l.id" class="dl-layer">
      <h3 v-if="live.layers.length > 1">{{ l.title }}</h3>
      <p v-if="live.layers.length > 1 && l.description">{{ l.description }}</p>
      <div class="dl-scroll">
        <table>
          <thead><tr><th scope="col">Pixels</th><th v-for="[k, f] in kinds(l)" :key="f" scope="col">{{ k }}</th></tr></thead>
          <tbody>
            <tr v-for="s in SIZES.filter((s) => has(l, s))" :key="s">
              <th scope="row">{{ px(s) }}</th>
              <td v-for="[k, f] in kinds(l)" :key="f">
                <a :href="`/images/${s}/${f}`" :aria-label="`${l.title}, ${k.toLowerCase()}, ${px(s)}`" target="_blank">{{ f.split('.').pop().toUpperCase() }}</a>
                <small>{{ bytes(live.files[s]?.[f]) }}</small>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
