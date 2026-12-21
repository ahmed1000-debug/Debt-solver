<script setup lang="ts">
import { IconCheck } from '@tabler/icons-vue'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import BaseButton from '@/components/ui/BaseButton.vue'
import { useFormat } from '@/composables/useFormat'
import type { ProposalState } from '@/stores/advisor'

const props = defineProps<{ state: ProposalState }>()
defineEmits<{ confirm: []; reject: [] }>()

const { t } = useI18n()
const { number, money } = useFormat()

const proposal = computed(() => props.state.proposal)
const data = computed(() => proposal.value.payload.data as Record<string, any>)
const busy = computed(() => props.state.status === 'working')

interface Line { label: string; value: string }

/** What the change is, in a few plain lines. */
const lines = computed<Line[]>(() => {
  const d = data.value
  if (proposal.value.kind === 'remove_debt')
    return [
      { label: `${d.name} · ${d.lender}`, value: '' },
      { label: t('proposal.balance'), value: money(d.balance) },
    ]
  if (proposal.value.kind === 'update_profile')
    return [
      { label: t('proposal.income'), value: money(d.monthly_income) },
      { label: t('proposal.essentials'), value: money(d.monthly_essentials) },
      { label: t('proposal.goal'), value: t(`goal.${d.goal}.title`) },
    ]
  return [
    { label: `${d.name} · ${d.lender}`, value: '' },
    {
      label: t('proposal.perMonthFor', { amount: money(d.monthly_payment), n: d.months_left }),
      value: '',
    },
  ]
})

/** Before and after for the numbers the change affects. */
const impact = computed<Line[]>(() => {
  const summary = proposal.value.summary
  if (!summary) return []
  const { before, after } = summary
  const rows: Line[] = [
    { label: t('proposal.monthly'), value: `${number(before.monthly_obligations)} → ${number(after.monthly_obligations)}` },
    { label: t('proposal.leftAfter'), value: `${number(before.free_cash_flow)} → ${number(after.free_cash_flow)}` },
  ]
  if (before.months_to_debt_free !== null && after.months_to_debt_free !== null)
    rows.push({
      label: t('proposal.debtFree'),
      value: `${t('common.monthsShort', { n: before.months_to_debt_free })} → ${t('common.monthsShort', { n: after.months_to_debt_free })}`,
    })
  return rows
})
</script>

<template>
  <div class="mt-2.5 rounded-2xl border border-line bg-card p-3.5 text-sm">
    <p class="mb-1.5 font-bold text-ink">{{ t(`proposal.${proposal.kind}`) }}</p>
    <div v-for="line in lines" :key="line.label" class="flex justify-between gap-3 py-0.5 text-ink">
      <span>{{ line.label }}</span><span v-if="line.value">{{ line.value }}</span>
    </div>
    <div v-if="impact.length" class="mt-2 border-t border-line pt-2">
      <div v-for="row in impact" :key="row.label" class="flex justify-between gap-3 py-0.5 text-[13px] text-ink2">
        <span>{{ row.label }}</span><bdi class="text-ink">{{ row.value }}</bdi>
      </div>
    </div>

    <div class="mt-3 flex items-center gap-2">
      <template v-if="state.status === 'confirmed'">
        <span class="inline-flex items-center gap-1 text-[13px] text-ok-fg">
          <IconCheck :size="16" />{{ t(`proposal.done.${proposal.kind}`) }}
        </span>
      </template>
      <span v-else-if="state.status === 'rejected'" class="text-[13px] text-muted">{{ t('proposal.dismissed') }}</span>
      <template v-else>
        <BaseButton variant="primary" :loading="busy" @click="$emit('confirm')">{{ t('proposal.confirm') }}</BaseButton>
        <BaseButton :loading="busy" @click="$emit('reject')">{{ t('proposal.reject') }}</BaseButton>
        <span v-if="state.status === 'failed'" class="text-xs text-bad-fg" role="alert">{{ t('proposal.failed') }}</span>
      </template>
    </div>
  </div>
</template>
