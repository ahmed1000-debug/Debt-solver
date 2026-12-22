import { describe, expect, it } from 'vitest'

import { addMonths, monthWeeks, startOfWeek, weekDays } from '@/utils/calendar'

describe('calendar dates', () => {
  it('finds the start of the week for either week start', () => {
    expect(startOfWeek('2024-01-17', 1)).toBe('2024-01-15') // Wednesday -> Monday
    expect(startOfWeek('2024-01-17', 6)).toBe('2024-01-13') // Wednesday -> Saturday
    expect(startOfWeek('2024-01-15', 1)).toBe('2024-01-15')
  })

  it('lists seven consecutive days, across a month end', () => {
    expect(weekDays('2024-01-31', 1)).toEqual([
      '2024-01-29', '2024-01-30', '2024-01-31', '2024-02-01', '2024-02-02', '2024-02-03', '2024-02-04',
    ])
  })

  it('moves by months from the first of the month', () => {
    expect(addMonths('2024-01-31', 1)).toBe('2024-02-01')
    expect(addMonths('2024-12-15', 1)).toBe('2025-01-01')
    expect(addMonths('2024-01-10', -1)).toBe('2023-12-01')
  })

  it('covers a whole month with full weeks', () => {
    const weeks = monthWeeks('2024-02-10', 1)
    expect(weeks.every((week) => week.length === 7)).toBe(true)
    expect(weeks[0]).toContain('2024-02-01')
    expect(weeks[weeks.length - 1]).toContain('2024-02-29')
  })
})
