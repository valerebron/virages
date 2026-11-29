<template>
  <div class="log">
    {{ lux !== null ? lux.toFixed(1) + ' lx' : '-- lx' }}<br>
    {{ nfc ?? '--' }}<br>
    Fichiers : {{ permissionGranted ? 'activées' : 'désactivées' }}
  </div>
</template>

<script setup lang="ts">
import { useLightSensor } from '@/composables/useLightSensor'
import { useNfc } from '@/composables/useNfc'
import { useFileStorage } from '@/composables/useFileStorage'

const lux = useLightSensor()
const nfc = useNfc()
const { permissionGranted } = useFileStorage()
</script>

<style>
.log {
  position: fixed;
  background-color: black;
  bottom: 0;
  padding: 10px;
  color: white;
  width: 100%;
}
</style>
