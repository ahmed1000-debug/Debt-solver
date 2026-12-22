import { computed, onBeforeUnmount, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { advisorApi } from '@/api/advisor'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useToast } from '@/composables/useToast'
import type { AttachmentRef } from '@/types/api'

export const MAX_FILES = 5
export const MAX_FILE_BYTES = 10 * 1024 * 1024
export const ACCEPT = '.pdf,.docx,.xlsx,.csv,.txt,image/png,image/jpeg,image/webp'
const IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/webp']

export interface PendingFile {
  key: number
  name: string
  label: string
  preview?: string
  status: 'uploading' | 'ready' | 'error'
  ref?: AttachmentRef
}

let nextKey = 1

function labelOf(file: File): string {
  if (IMAGE_TYPES.includes(file.type)) return 'IMAGE'
  return (file.name.split('.').pop() ?? 'FILE').toUpperCase()
}

/** Files chosen for the next message: uploaded in the background, removable until sent. */
export function useAttachments() {
  const { t } = useI18n()
  const toast = useToast()
  const messageFor = useErrorMessage()
  const items = ref<PendingFile[]>([])

  const uploading = computed(() => items.value.some((item) => item.status === 'uploading'))
  const ready = computed(() => items.value.flatMap((item) => (item.ref ? [item.ref] : [])))

  async function upload(file: File): Promise<void> {
    const item: PendingFile = {
      key: nextKey++, name: file.name, label: labelOf(file), status: 'uploading',
      preview: IMAGE_TYPES.includes(file.type) ? URL.createObjectURL(file) : undefined,
    }
    items.value.push(item)
    const live = items.value[items.value.length - 1]
    try {
      live.ref = await advisorApi.uploadFile(file)
      live.status = 'ready'
    } catch (error) {
      toast.show(`${file.name}: ${messageFor(error)}`, 'error')
      drop(item.key)
    }
  }

  function add(files: File[]): void {
    for (const file of files) {
      if (items.value.length >= MAX_FILES) return void toast.show(t('chat.tooManyFiles', { n: MAX_FILES }), 'error')
      if (file.size > MAX_FILE_BYTES) {
        toast.show(`${file.name}: ${t('chat.fileTooLarge')}`, 'error')
        continue
      }
      void upload(file)
    }
  }

  function drop(key: number): void {
    const item = items.value.find((candidate) => candidate.key === key)
    if (item?.preview) URL.revokeObjectURL(item.preview)
    items.value = items.value.filter((candidate) => candidate.key !== key)
  }

  function remove(key: number): void {
    const id = items.value.find((candidate) => candidate.key === key)?.ref?.id
    drop(key)
    if (id !== undefined) advisorApi.removeFile(id).catch(() => {})
  }

  /** Forget the tiles once their files have been sent (the server keeps them). */
  function clear(): void {
    items.value.forEach((item) => item.preview && URL.revokeObjectURL(item.preview))
    items.value = []
  }

  onBeforeUnmount(clear)
  return { items, uploading, ready, add, remove, clear }
}
