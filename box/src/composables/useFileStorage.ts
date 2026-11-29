import { ref, onMounted, onUnmounted, readonly, type Ref } from 'vue'
import { Capacitor } from '@capacitor/core'
import type { AppFileStoragePlugin, FileStorageEvent, PermissionStatus, WriteFileOptions, DeleteFileOptions } from '@/types/capacitor'

export interface UseFileStorageReturn {
  permissionGranted: Readonly<Ref<boolean>>
  permissionChecked: Readonly<Ref<boolean>>
  lastCreatedFile: Readonly<Ref<string | null>>
  createFile: () => Promise<void>
  deleteFile: () => Promise<void>
  requestPermission: () => Promise<void>
}

export function useFileStorage(): UseFileStorageReturn {
  const permissionGranted = ref(false)
  const permissionChecked = ref(false)
  const lastCreatedFile = ref<string | null>(null)

  let plugin: AppFileStoragePlugin | null = null
  let listenerRemover: (() => void) | null = null

  const hasPermission = (status: Partial<PermissionStatus> & Record<string, unknown>) =>
    Boolean(
      status.hasManageStoragePermission ||
      status.hasWriteExternalStoragePermission ||
      status.manageExternalStorage === true ||
      status.manageExternalStorage === 'granted' ||
      status.writeExternalStorage === true ||
      status.writeExternalStorage === 'granted'
    )

  const initializePlugin = async () => {
    if (!Capacitor.isPluginAvailable('AppFileStorage')) return
    plugin = (Capacitor as any).Plugins.AppFileStorage as AppFileStoragePlugin
  }

  const setupListener = async () => {
    if (!plugin) return

    try {
      const { remove } = await plugin.addListener('fileStorageEvent', (event: FileStorageEvent) => {
        if (event.event !== 'log') return
        const msg = event.message || ''
        if (
          msg.includes('MANAGE_EXTERNAL_STORAGE: GRANTED') ||
          msg.includes('WRITE_EXTERNAL_STORAGE: GRANTED')
        ) {
          permissionGranted.value = true
        } else if (
          msg.includes('MANAGE_EXTERNAL_STORAGE: NOT GRANTED') ||
          msg.includes('WRITE_EXTERNAL_STORAGE: NOT GRANTED')
        ) {
          permissionGranted.value = false
        }
      })
      listenerRemover = remove
    } catch {
      // Plugin listener unavailable
    }
  }

  const checkPermissions = async () => {
    if (!plugin) return
    try {
      const status = await plugin.checkPermissions() as Partial<PermissionStatus> & Record<string, unknown>
      permissionGranted.value = hasPermission(status)
    } catch {
      // Ignore permission check errors
    } finally {
      permissionChecked.value = true
    }
  }

  const requestPermission = async () => {
    if (!plugin) return
    try {
      await plugin.requestPermissions()
    } catch {
      // Ignore request errors
    }
  }

  const createFile = async () => {
    if (!plugin) return

    const fileName = `box_${Date.now()}.txt`
    const content = `Created: ${new Date().toISOString()}\nFrom box app`
    const options: WriteFileOptions = { fileName, content, directory: '' }

    try {
      await plugin.writeFile(options)
      lastCreatedFile.value = fileName
    } catch {
      // Ignore write errors
    }
  }

  const deleteFile = async () => {
    if (!plugin || !lastCreatedFile.value) return

    const options: DeleteFileOptions = { fileName: lastCreatedFile.value, directory: '' }

    try {
      await plugin.deleteFile(options)
      lastCreatedFile.value = null
    } catch {
      // Ignore delete errors
    }
  }

  const onVisibilityChange = () => {
    if (document.visibilityState === 'visible') checkPermissions()
  }

  onMounted(async () => {
    await initializePlugin()
    await setupListener()
    await checkPermissions()
    document.addEventListener('visibilitychange', onVisibilityChange)
  })

  onUnmounted(() => {
    if (listenerRemover) listenerRemover()
    document.removeEventListener('visibilitychange', onVisibilityChange)
  })

  return {
    permissionGranted: readonly(permissionGranted),
    permissionChecked: readonly(permissionChecked),
    lastCreatedFile: readonly(lastCreatedFile),
    createFile,
    deleteFile,
    requestPermission,
  }
}
