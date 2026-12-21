const DAY_MS = 86_400_000

/** Today as YYYY-MM-DD in local time. */
export function todayIso(): string {
  return toIso(new Date())
}

export function addDaysIso(days: number): string {
  const day = new Date(`${todayIso()}T00:00:00`)
  day.setDate(day.getDate() + days)
  return toIso(day)
}

function toIso(day: Date): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${day.getFullYear()}-${pad(day.getMonth() + 1)}-${pad(day.getDate())}`
}

/** Whole days from today until `iso` (negative when it has passed). */
export function daysUntil(iso: string): number {
  const today = new Date(`${todayIso()}T00:00:00`).getTime()
  return Math.round((new Date(`${iso}T00:00:00`).getTime() - today) / DAY_MS)
}
