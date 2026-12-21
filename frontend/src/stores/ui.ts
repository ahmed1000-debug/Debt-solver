import { defineStore } from 'pinia'
import { ref, watch } from 'vue'

import { i18n, saveLocale, savedLocale } from '@/i18n'
import type { Locale } from '@/types/api'

export type Theme = 'light' | 'dark'
const THEME_KEY = 'dahab.theme'

/** Look and language preferences, applied to the page and remembered between visits. */
export const useUiStore = defineStore('ui', () => {
  const theme = ref<Theme>(localStorage.getItem(THEME_KEY) === 'dark' ? 'dark' : 'light')
  const locale = ref<Locale>(savedLocale())
  const sidebarCollapsed = ref(false)

  watch(
    theme,
    (value) => {
      document.documentElement.dataset.theme = value
      localStorage.setItem(THEME_KEY, value)
    },
    { immediate: true },
  )

  watch(
    locale,
    (value) => {
      i18n.global.locale.value = value
      document.documentElement.lang = value
      document.documentElement.dir = value === 'ar' ? 'rtl' : 'ltr'
      saveLocale(value)
    },
    { immediate: true },
  )

  const toggleTheme = () => (theme.value = theme.value === 'light' ? 'dark' : 'light')

  return { theme, locale, sidebarCollapsed, toggleTheme }
})
