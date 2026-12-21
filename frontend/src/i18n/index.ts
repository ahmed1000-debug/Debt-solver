import { createI18n } from 'vue-i18n'

import ar from '@/i18n/ar.json'
import en from '@/i18n/en.json'
import type { Locale } from '@/types/api'

const LOCALE_KEY = 'dahab.locale'

export function savedLocale(): Locale {
  return localStorage.getItem(LOCALE_KEY) === 'en' ? 'en' : 'ar'
}

export function saveLocale(locale: Locale): void {
  localStorage.setItem(LOCALE_KEY, locale)
}

export const i18n = createI18n({
  legacy: false,
  locale: savedLocale(),
  fallbackLocale: 'en',
  messages: { ar, en },
})
