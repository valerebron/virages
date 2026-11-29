import { ref, onMounted, onUnmounted, readonly, type Ref } from 'vue'
import { Capacitor } from '@capacitor/core'
import type { AppNfcPlugin, NfcEvent } from '@/types/capacitor'

export function useNfc(): Readonly<Ref<string | null>> {
  const value = ref<string | null>(null)

  let plugin: AppNfcPlugin | null = null
  let listenerRemover: (() => void) | null = null

  const initializePlugin = async () => {
    if (!Capacitor.isPluginAvailable('AppNfc')) return
    plugin = (Capacitor as any).Plugins.AppNfc as AppNfcPlugin
  }

  const setupListener = async () => {
    if (!plugin) return

    try {
      const { remove } = await plugin.addListener('nfcEvent', (event: NfcEvent) => {
        if (event.event === 'tag_detected') {
          const payloads = (event.ndefRecords ?? [])
            .map((r) => r.payload)
            .filter((p): p is string => !!p)
          value.value = payloads.length > 0 ? payloads.join('\n---\n') : event.tagId ?? null
        } else if (event.event === 'tag_lost' || event.event === 'tag_removed') {
          value.value = null
        }
      })
      listenerRemover = remove
    } catch {
      // Plugin listener unavailable
    }
  }

  const startListening = async () => {
    if (!plugin) return
    try {
      await plugin.startListening()
    } catch {
      // Ignore start errors
    }
  }

  const stopListening = async () => {
    if (!plugin) return
    try {
      await plugin.stopListening()
    } catch {
      // Ignore stop errors
    }
  }

  onMounted(async () => {
    await initializePlugin()
    await setupListener()
    await startListening()
  })

  onUnmounted(async () => {
    if (listenerRemover) listenerRemover()
    await stopListening()
  })

  return readonly(value)
}
