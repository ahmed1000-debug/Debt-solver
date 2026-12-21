import { onBeforeUnmount, onMounted, type Ref } from 'vue'

/** Runs `onOutside` when the user clicks away from `target` or presses Escape. */
export function useClickOutside(target: Ref<HTMLElement | null>, onOutside: () => void) {
  const onPointer = (event: PointerEvent) => {
    if (target.value && !target.value.contains(event.target as Node)) onOutside()
  }
  const onKey = (event: KeyboardEvent) => {
    if (event.key === 'Escape') onOutside()
  }
  onMounted(() => {
    document.addEventListener('pointerdown', onPointer)
    document.addEventListener('keydown', onKey)
  })
  onBeforeUnmount(() => {
    document.removeEventListener('pointerdown', onPointer)
    document.removeEventListener('keydown', onKey)
  })
}
