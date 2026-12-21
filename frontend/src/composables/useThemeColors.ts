import { nextTick, ref, watch } from 'vue'

import { useUiStore } from '@/stores/ui'

export interface ThemeColors {
  navy: string
  gold: string
  ink2: string
  muted: string
  line: string
  card: string
}

function read(): ThemeColors {
  const style = getComputedStyle(document.documentElement)
  const get = (name: string) => style.getPropertyValue(name).trim()
  return {
    navy: get('--navy'), gold: get('--gold'), ink2: get('--ink2'),
    muted: get('--muted'), line: get('--line'), card: get('--card'),
  }
}

/** The theme's colors as plain values, for libraries (like charts) that can't use CSS variables. */
export function useThemeColors() {
  const ui = useUiStore()
  const colors = ref<ThemeColors>(read())
  watch(
    () => ui.theme,
    async () => {
      await nextTick()
      colors.value = read()
    },
  )
  return colors
}
