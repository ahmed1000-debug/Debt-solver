<script setup lang="ts">
import { IconCash, IconPencil, IconTrash } from '@tabler/icons-vue'
import { useI18n } from 'vue-i18n'

import { useFormat } from '@/composables/useFormat'
import type { Debt, EarlySettlement } from '@/types/api'

defineProps<{ debts: Debt[]; settlements: Record<number, EarlySettlement> }>()
defineEmits<{ pay: [debt: Debt]; edit: [debt: Debt]; remove: [debt: Debt] }>()

const { t } = useI18n()
const { money, number } = useFormat()

const progress = (debt: Debt) => ((debt.total_months - debt.months_left) / debt.total_months) * 100
</script>

<template>
  <div class="overflow-x-auto">
    <table class="w-full text-[13px]">
      <thead>
        <tr class="text-xs text-muted">
          <th class="px-1.5 py-1 text-start font-medium">{{ t('dashboard.colDebt') }}</th>
          <th class="px-1.5 py-1 text-start font-medium">{{ t('dashboard.colLeft') }}</th>
          <th class="px-1.5 py-1 text-start font-medium">{{ t('dashboard.colMonthly') }}</th>
          <th class="w-1/4 px-1.5 py-1 text-start font-medium">{{ t('dashboard.colPaid') }}</th>
          <th />
        </tr>
      </thead>
      <tbody>
        <tr v-for="debt in debts" :key="debt.id" class="border-t border-line align-middle">
          <td class="px-1.5 py-2">
            <p class="font-bold text-ink">{{ debt.name }}</p>
            <p class="text-xs text-ink2">{{ debt.lender }} · {{ money(debt.balance) }}</p>
            <p v-if="settlements[debt.id]?.worth_it" class="text-xs text-ok-fg">
              {{ t('dashboard.settleSave', { amount: money(settlements[debt.id].savings) }) }}
            </p>
          </td>
          <td class="px-1.5 py-2 text-ink">{{ t('common.monthsShort', { n: debt.months_left }) }}</td>
          <td class="px-1.5 py-2 text-ink">{{ number(debt.monthly_payment) }}</td>
          <td class="px-1.5 py-2">
            <div class="h-2 overflow-hidden rounded bg-hover"><div class="h-full rounded bg-navy" :style="{ width: `${progress(debt)}%` }" /></div>
          </td>
          <td class="whitespace-nowrap px-1.5 py-2 text-end">
            <button type="button" class="inline-flex size-7 items-center justify-center rounded-lg text-ink2 hover:bg-active hover:text-ink" :aria-label="`${t('dashboard.pay')}: ${debt.name}`" @click="$emit('pay', debt)"><IconCash :size="17" /></button>
            <button type="button" class="inline-flex size-7 items-center justify-center rounded-lg text-ink2 hover:bg-active hover:text-ink" :aria-label="`${t('common.edit')}: ${debt.name}`" @click="$emit('edit', debt)"><IconPencil :size="17" /></button>
            <button type="button" class="inline-flex size-7 items-center justify-center rounded-lg text-ink2 hover:bg-active hover:text-ink" :aria-label="`${t('common.delete')}: ${debt.name}`" @click="$emit('remove', debt)"><IconTrash :size="17" /></button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
