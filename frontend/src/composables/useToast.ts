import { ref } from 'vue'

export interface Toast {
  id: number
  message: string
  kind: 'success' | 'error'
}

const toasts = ref<Toast[]>([])
let nextId = 1
const LIFETIME_MS = 3000

/** Short messages that fade away on their own. The list is shared app-wide. */
export function useToast() {
  function show(message: string, kind: Toast['kind'] = 'success') {
    const id = nextId++
    toasts.value.push({ id, message, kind })
    setTimeout(() => dismiss(id), LIFETIME_MS)
  }
  function dismiss(id: number) {
    toasts.value = toasts.value.filter((toast) => toast.id !== id)
  }
  return { toasts, show, dismiss }
}
