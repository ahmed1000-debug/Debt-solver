import { computed, ref } from 'vue'

import { useErrorMessage } from '@/composables/useErrorMessage'
import { useDebtsStore } from '@/stores/debts'
import { usePlanStore } from '@/stores/plan'
import { useProfileStore } from '@/stores/profile'
import type { Debt, ScheduleItem } from '@/types/api'
import { addDays, addMonths, monthStart } from '@/utils/calendar'
import { todayIso } from '@/utils/dates'

const SCHEDULE_DAYS = 730

export type CalendarMode = 'week' | 'month'

/** Calendar position plus the debts, their due dates and the pay-first order. */
export function useCalendar() {
  const debts = useDebtsStore()
  const plan = usePlanStore()
  const profile = useProfileStore()
  const messageFor = useErrorMessage()

  const anchor = ref(todayIso())
  const mode = ref<CalendarMode>('week')
  const loading = ref(true)
  const error = ref<string | null>(null)

  async function load(): Promise<void> {
    loading.value = true
    error.value = null
    try {
      await Promise.all([debts.fetch(), debts.fetchSchedule(SCHEDULE_DAYS), profile.fetch()])
      if (debts.active.length) await plan.compare(0)
    } catch (e) {
      error.value = messageFor(e)
    } finally {
      loading.value = false
    }
  }

  /** Active debts in the order the chosen goal says to pay them. */
  const priority = computed<Debt[]>(() => {
    const byId = new Map(debts.active.map((debt) => [debt.id, debt]))
    const order = plan.strategies ? plan.strategies[plan.strategies.recommended].order : []
    const ranked = order.flatMap((id) => byId.get(id) ?? [])
    const rest = debts.active.filter((debt) => !order.includes(debt.id))
    return [...ranked, ...rest]
  })

  const rankOf = computed(() => new Map(priority.value.map((debt, i) => [debt.id, i + 1])))

  const eventsByDay = computed(() => {
    const days = new Map<string, ScheduleItem[]>()
    for (const item of debts.schedule) days.set(item.due_date, [...(days.get(item.due_date) ?? []), item])
    return days
  })

  const step = (direction: 1 | -1) => {
    anchor.value = mode.value === 'week' ? addDays(anchor.value, 7 * direction) : addMonths(anchor.value, direction)
  }
  const today = () => (anchor.value = todayIso())
  const jumpToMonth = (iso: string) => (anchor.value = monthStart(iso))
  const openWeekOf = (iso: string) => {
    anchor.value = iso
    mode.value = 'week'
  }

  return {
    anchor, mode, loading, error, priority, rankOf, eventsByDay, goal: computed(() => profile.profile?.goal),
    load, step, today, jumpToMonth, openWeekOf,
  }
}
