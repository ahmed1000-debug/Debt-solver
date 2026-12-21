import { onBeforeUnmount, onMounted, ref } from 'vue'

/** True while the browser window matches a CSS media query. */
export function useMediaQuery(query: string) {
  const list = window.matchMedia(query)
  const matches = ref(list.matches)
  const update = (event: MediaQueryListEvent) => (matches.value = event.matches)
  onMounted(() => list.addEventListener('change', update))
  onBeforeUnmount(() => list.removeEventListener('change', update))
  return matches
}
