<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import BaseBadge from '@/components/ui/BaseBadge.vue'
import { useFormat } from '@/composables/useFormat'
import type { Debt, Goal } from '@/types/api'
import { daysUntil } from '@/utils/dates'

const props = defineProps<{ debts: Debt[]; goal?: Goal; activeId: number | null }>()
defineEmits<{ hover: [debtId: number | null] }>()

const { t } = useI18n()
const { money, number } = useFormat()
const subtitle = computed(() => t(props.goal === 'fastest' ? 'calendar.fastestHint' : 'calendar.cheapestHint'))

function dueText(debt: Debt): string {
  const days = daysUntil(debt.next_due_date)
  if (days < 0) return t('dashboard.daysLate', { n: Math.abs(days) })
  return days === 0 ? t('dashboard.today') : t('dashboard.inDays', { n: days })
}
</script>

<template>
  <aside class="flex min-h-0 w-full flex-col rounded-2xl border border-line bg-card lg:w-[300px] lg:flex-none">
    <header class="px-3.5 pb-2 pt-3">
      <h2 class="text-sm font-bold text-ink">{{ t('calendar.priority') }}</h2>
      <p class="text-xs text-ink2">{{ subtitle }}</p>
    </header>
    <p v-if="!debts.length" class="px-3.5 py-4 text-sm text-ink2">{{ t('calendar.noDebts') }}</p>
    <ol v-else class="no-scrollbar min-h-0 flex-1 overflow-y-auto px-2 pb-2">
      <li
        v-for="(debt, i) in debts"
        :key="debt.id"
        :class="['mb-1.5 rounded-xl border p-2.5 transition-colors', activeId === debt.id ? 'border-gold bg-hover' : 'border-line']"
        @mouseenter="$emit('hover', debt.id)"
        @mouseleave="$emit('hover', null)"
      >
        <div class="flex items-center gap-2">
          <span :class="['flex size-6 shrink-0 items-center justify-center rounded-full text-xs font-bold', i === 0 ? 'bg-gold text-[#1b1b1d]' : 'bg-active text-ink']">
            {{ number(i + 1) }}
          </span>
          <div class="min-w-0 flex-1">
            <p class="truncate text-[13px] font-bold text-ink">{{ debt.name }}</p>
            <p class="truncate text-xs text-ink2">{{ debt.lender }}</p>
          </div>
          <BaseBadge v-if="i === 0" tone="gold">{{ t('calendar.payFirst') }}</BaseBadge>
        </div>
        <dl class="mt-2 grid grid-cols-3 gap-1 text-xs">
          <div><dt class="text-ink2">{{ t('calendar.left') }}</dt><dd class="font-bold text-ink">{{ money(debt.balance) }}</dd></div>
          <div><dt class="text-ink2">{{ t('calendar.perMonth') }}</dt><dd class="font-bold text-ink">{{ money(debt.monthly_payment) }}</dd></div>
          <div><dt class="text-ink2">{{ t('calendar.next') }}</dt><dd :class="['font-bold', daysUntil(debt.next_due_date) < 0 ? 'text-bad-fg' : 'text-ink']">{{ dueText(debt) }}</dd></div>
        </dl>
      </li>
    </ol>
  </aside>
</template>
