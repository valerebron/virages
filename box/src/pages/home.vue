<template>
  <div class="screen-centered p-4">
    <Card v-if="nfc" :card="card" />
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import { Card, CardData } from 'card'
import { useNfc } from '@/composables/useNfc'

const nfc = useNfc()

const route = useRoute()
const id = route.params.id ?? 'default'

const mp3Url = new URL(`../../../card/src/assets/${id}.mp3`, import.meta.url).href
const jpgUrl = new URL(`../../../card/src/assets/${id}.jpg`, import.meta.url).href

const card = ref<CardData>({
  fileUrl: mp3Url,
  coverUrl: jpgUrl,
  color: '#6b7280',
  artist: 'Artist',
  title: 'Title',
  unicode: '🃁',
})

</script>

<style>
@import 'card/style.css';
</style>
