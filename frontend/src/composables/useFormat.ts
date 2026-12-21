import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

/** Number, money, percent and date formatting that follows the active language.
 * Digits are always 0-9, also in Arabic, to match what the assistant writes. */
export function useFormat() {
  const { locale, t } = useI18n()
  const tag = computed(() => (locale.value === 'ar' ? 'ar-EG-u-nu-latn' : 'en-GB'))

  const number = (value: number, maximumFractionDigits = 0) =>
    new Intl.NumberFormat(tag.value, { maximumFractionDigits }).format(value)

  const money = (value: number) => `${number(value)} ${t('common.egp')}`

  const percent = (ratio: number, maximumFractionDigits = 0) =>
    `${number(ratio * 100, maximumFractionDigits)}%`

  const date = (iso: string, options: Intl.DateTimeFormatOptions = { dateStyle: 'medium' }) =>
    new Intl.DateTimeFormat(tag.value, options).format(new Date(iso))

  const monthYear = (iso: string) => date(iso, { month: 'short', year: 'numeric' })

  return { number, money, percent, date, monthYear }
}
