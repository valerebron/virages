<template>
  <div v-if="open" class="overlay">
    <div class="modal">
      <h2 class="title">Accès aux fichiers requis</h2>
      <p class="text">Autorise l’accès aux fichiers pour créer et lire des fichiers depuis l’app.</p>
      <div class="actions">
        <button class="btn primary" @click="requestPermission">Autoriser</button>
        <button class="btn" @click="open = false">Plus tard</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useFileStorage } from '@/composables/useFileStorage'

const { permissionGranted, permissionChecked, requestPermission } = useFileStorage()
const dismissed = ref(false)

const open = computed(() => permissionChecked.value && !permissionGranted.value && !dismissed.value)

watch(permissionGranted, (granted) => {
  if (granted) dismissed.value = false
})
</script>

<style scoped>
.overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  z-index: 1000;
}
.modal {
  width: 100%;
  max-width: 420px;
  background: #161b22;
  border: 1px solid #30363d;
  border-radius: 12px;
  padding: 20px;
  color: #c9d1d9;
  font-family: monospace;
}
.title {
  margin: 0 0 8px;
  font-size: 16px;
}
.text {
  margin: 0 0 16px;
  font-size: 13px;
  line-height: 1.5;
  color: #8b949e;
}
.actions {
  display: flex;
  gap: 8px;
}
.btn {
  flex: 1;
  padding: 10px 12px;
  border: 1px solid #30363d;
  border-radius: 6px;
  background: #21262d;
  color: #c9d1d9;
  font-family: inherit;
  cursor: pointer;
}
.btn.primary {
  border-color: #3fb950;
}
</style>
