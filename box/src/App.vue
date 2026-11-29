<template>
  <router-view />
  <FilePermissionModal v-if="isApp" />
  <Android v-if="isApp" />
</template>

<script setup lang="ts">
import FilePermissionModal from '@/components/FilePermissionModal.vue'
import { isApp } from '@/utils/isApp'
import Android from '@/components/Android.vue'
</script>
