import { defineStore } from 'pinia'
import { ref } from 'vue'

import { plansApi } from '@/api/plans'
import type { Debt, EarlySettlement, Strategies, Summary, WhatIf } from '@/types/api'

export const usePlanStore = defineStore('plan', () => {
  const summary = ref<Summary | null>(null)
  const strategies = ref<Strategies | null>(null)
  const whatIf = ref<WhatIf | null>(null)
  const settlements = ref<Record<number, EarlySettlement>>({})

  async function fetchSummary(): Promise<void> {
    summary.value = await plansApi.summary()
  }

  async function compare(extraMonthly: number): Promise<void> {
    strategies.value = await plansApi.strategies(extraMonthly)
  }

  async function simulate(extraMonthly: number, incomeDropPct: number): Promise<void> {
    whatIf.value = await plansApi.whatIf(extraMonthly, incomeDropPct)
  }

  async function fetchSettlements(debts: Debt[]): Promise<void> {
    const results = await Promise.all(debts.map((debt) => plansApi.earlySettlement(debt.id)))
    settlements.value = Object.fromEntries(debts.map((debt, i) => [debt.id, results[i]]))
  }

  function clear(): void {
    summary.value = null
    strategies.value = null
    whatIf.value = null
    settlements.value = {}
  }

  return { summary, strategies, whatIf, settlements, fetchSummary, compare, simulate, fetchSettlements, clear }
})
