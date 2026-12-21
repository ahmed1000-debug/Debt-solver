<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import BaseBadge from '@/components/ui/BaseBadge.vue'
import { useFormat } from '@/composables/useFormat'
import type { WhatIf } from '@/types/api'

const extra = defineModel<number>('extra', { required: true })
const incomeDrop = defineModel<number>('incomeDrop', { required: true })
const props = defineProps<{ whatIf: WhatIf | null }>()

const { t } = useI18n()
const { money, number } = useFormat()

const EXTRA_MAX = 5000
const DROP_MAX = 50

const consequence = computed(() => {
  const result = props.whatIf
  if (!result || incomeDrop.value === 0) return null
  if (result.monthly_shortfall > 0)
    return { tone: 'bad' as const, text: t('dashboard.shortfall', { amount: money(result.monthly_shortfall) }) }
  if (result.delta_months > 0)
    return { tone: 'gold' as const, text: t('dashboard.delay', { n: result.delta_months }) }
  return null
})
</script>

<template>
  <div class="mt-1 flex flex-col gap-1.5 text-[13px] text-ink2">
    <label class="flex items-center gap-2">
      <span class="w-36 shrink-0">{{ t('dashboard.payExtra') }}</span>
      <input v-model.number="extra" type="range" min="0" :max="EXTRA_MAX" step="100" class="flex-1 accent-gold" />
      <b class="w-24 text-end text-ink">{{ money(extra) }}</b>
    </label>
    <label class="flex items-center gap-2">
      <span class="w-36 shrink-0">{{ t('dashboard.incomeDrop') }}</span>
      <input v-model.number="incomeDrop" type="range" min="0" :max="DROP_MAX" step="5" class="flex-1 accent-gold" />
      <b class="w-24 text-end text-ink">{{ number(incomeDrop) }}%</b>
    </label>
    <div v-if="consequence" class="mt-0.5"><BaseBadge :tone="consequence.tone">{{ consequence.text }}</BaseBadge></div>
  </div>
</template>
