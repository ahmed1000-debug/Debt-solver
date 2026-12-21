import { api } from '@/api/client'
import type { EarlySettlement, Strategies, Summary, WhatIf } from '@/types/api'

export const plansApi = {
  summary: () => api.get<Summary>('/plans/summary'),
  strategies: (extraMonthly: number) =>
    api.post<Strategies>('/plans/strategies', { extra_monthly: extraMonthly }),
  whatIf: (extraMonthly: number, incomeDropPct: number) =>
    api.post<WhatIf>('/plans/what-if', {
      extra_monthly: extraMonthly,
      income_drop_pct: incomeDropPct,
    }),
  earlySettlement: (debtId: number) =>
    api.post<EarlySettlement>('/plans/early-settlement', { debt_id: debtId }),
}
