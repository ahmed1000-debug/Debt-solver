<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import { useFormat } from '@/composables/useFormat'
import type { Debt, DebtCost } from '@/types/api'

const props = defineProps<{ debts: Debt[]; costs: DebtCost[] }>()
const { t } = useI18n()
const { money, percent } = useFormat()

const rows = computed(() =>
  props.costs.flatMap((cost) => {
    const debt = props.debts.find((d) => d.id === cost.debt_id)
    if (!debt) return []
    const extraShare = cost.total_cost > 0 ? Math.max(2, (cost.hidden_cost / cost.total_cost) * 100) : 0
    return [{ debt, cost, extraShare }]
  }),
)
</script>

<template>
  <ul>
    <li v-for="row in rows" :key="row.debt.id" class="flex items-center gap-3 border-t border-line py-2 first:border-t-0">
      <div class="w-24 shrink-0">
        <p class="truncate text-[13px] font-bold text-ink">{{ row.debt.name }}</p>
        <p class="truncate text-xs text-ink2">{{ row.debt.lender }}</p>
      </div>
      <div class="flex-1">
        <div class="flex h-2 overflow-hidden rounded bg-hover">
          <div class="bg-navy" :style="{ width: `${100 - row.extraShare}%` }" />
          <div class="bg-gold" :style="{ width: `${row.extraShare}%` }" />
        </div>
        <p class="mt-1 text-xs text-ink2">{{ t('dashboard.extra', { amount: money(row.cost.hidden_cost) }) }}</p>
      </div>
      <div class="w-16 text-end">
        <p class="font-bold text-ink">{{ percent(row.cost.effective_annual_rate, 1) }}</p>
        <p class="text-xs text-ink2">{{ t('dashboard.perYear') }}</p>
      </div>
    </li>
  </ul>
</template>
