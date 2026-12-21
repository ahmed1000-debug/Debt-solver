import { computed, onBeforeUnmount, ref, watch } from 'vue'

import { useErrorMessage } from '@/composables/useErrorMessage'
import { useDebtsStore } from '@/stores/debts'
import { usePlanStore } from '@/stores/plan'
import { useProfileStore } from '@/stores/profile'

const SLIDER_DELAY_MS = 250

/** Loads everything the dashboard shows and keeps the plan in step with its two sliders. */
export function useDashboard() {
  const debts = useDebtsStore()
  const plan = usePlanStore()
  const profile = useProfileStore()
  const messageFor = useErrorMessage()

  const extra = ref(0)
  const incomeDrop = ref(0)
  const loading = ref(true)
  const error = ref<string | null>(null)
  let timer: ReturnType<typeof setTimeout> | undefined

  const best = computed(() => (plan.strategies ? plan.strategies[plan.strategies.recommended] : null))

  async function refreshPlan(): Promise<void> {
    await Promise.all([plan.compare(extra.value), plan.simulate(extra.value, incomeDrop.value)])
  }

  async function load(): Promise<void> {
    loading.value = true
    error.value = null
    try {
      await Promise.all([debts.fetch(), debts.fetchSchedule(), plan.fetchSummary(), profile.fetch()])
      if (debts.active.length) await Promise.all([refreshPlan(), plan.fetchSettlements(debts.active)])
    } catch (e) {
      error.value = messageFor(e)
    } finally {
      loading.value = false
    }
  }

  watch([extra, incomeDrop], () => {
    clearTimeout(timer)
    timer = setTimeout(() => {
      if (debts.active.length) refreshPlan().catch((e) => (error.value = messageFor(e)))
    }, SLIDER_DELAY_MS)
  })
  onBeforeUnmount(() => clearTimeout(timer))

  return { extra, incomeDrop, loading, error, best, load }
}
