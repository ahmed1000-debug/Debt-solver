/** Date maths for the calendar. All dates are local YYYY-MM-DD strings. */
const pad = (n: number) => String(n).padStart(2, '0')

export function toIso(day: Date): string {
  return `${day.getFullYear()}-${pad(day.getMonth() + 1)}-${pad(day.getDate())}`
}

export function parseIso(iso: string): Date {
  return new Date(`${iso}T00:00:00`)
}

export function addDays(iso: string, days: number): string {
  const day = parseIso(iso)
  day.setDate(day.getDate() + days)
  return toIso(day)
}

/** First day of the month `months` away from the month of `iso`. */
export function addMonths(iso: string, months: number): string {
  const day = parseIso(iso)
  return toIso(new Date(day.getFullYear(), day.getMonth() + months, 1))
}

export const monthStart = (iso: string) => `${iso.slice(0, 7)}-01`

/** The first day of the week containing `iso`; `weekStart` is 0 (Sunday) to 6 (Saturday). */
export function startOfWeek(iso: string, weekStart: number): string {
  const offset = (parseIso(iso).getDay() - weekStart + 7) % 7
  return addDays(iso, -offset)
}

export function weekDays(iso: string, weekStart: number): string[] {
  const first = startOfWeek(iso, weekStart)
  return Array.from({ length: 7 }, (_, i) => addDays(first, i))
}

/** Whole weeks that cover the month of `iso` (4 to 6 rows of 7 days). */
export function monthWeeks(iso: string, weekStart: number): string[][] {
  const first = monthStart(iso)
  const last = addDays(addMonths(first, 1), -1)
  const weeks: string[][] = []
  for (let cursor = startOfWeek(first, weekStart); cursor <= last; cursor = addDays(cursor, 7)) {
    weeks.push(weekDays(cursor, weekStart))
  }
  return weeks
}
