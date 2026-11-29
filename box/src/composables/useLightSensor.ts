import { ref, onMounted, onUnmounted, readonly, type Ref } from 'vue'
import { Capacitor } from '@capacitor/core'
import type { AppLightSensorPlugin, LightSensorEvent } from '@/types/capacitor'

export function useLightSensor(): Readonly<Ref<number | null>> {
  const lux = ref<number | null>(null)

  let plugin: AppLightSensorPlugin | null = null
  let listenerRemover: (() => void) | null = null

  const initializePlugin = async () => {
    if (!Capacitor.isPluginAvailable('AppLightSensor')) return
    plugin = (Capacitor as any).Plugins.AppLightSensor as AppLightSensorPlugin
  }

  const setupListener = async () => {
    if (!plugin) return

    try {
      const { remove } = await plugin.addListener('lightSensorEvent', (event: LightSensorEvent) => {
        if (event.event !== 'log' || event.type !== 'lux') return
        const match = event.message?.match(/LUX:\s*([\d.]+)/)
        if (match) lux.value = parseFloat(match[1])
      })
      listenerRemover = remove
    } catch {
      // Plugin listener unavailable
    }
  }

  onMounted(async () => {
    await initializePlugin()
    await setupListener()
  })

  onUnmounted(() => {
    if (listenerRemover) listenerRemover()
  })

  return readonly(lux)
}
