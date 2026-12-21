import { useI18n } from 'vue-i18n'

import { ApiError } from '@/api/client'

/** Turns any thrown value into a sentence the user can read in their language. */
export function useErrorMessage() {
  const { t } = useI18n()
  return (error: unknown): string => {
    if (error instanceof ApiError) {
      if (error.code === 'network') return t('errors.network')
      return error.message || t('errors.generic')
    }
    return t('errors.generic')
  }
}
