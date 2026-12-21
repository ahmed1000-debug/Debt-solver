<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import BaseBadge from '@/components/ui/BaseBadge.vue'
import { useFormat } from '@/composables/useFormat'
import type { RiskLevel } from '@/types/api'

const props = defineProps<{ dti: number; risk: RiskLevel }>()
const { t } = useI18n()
const { percent } = useFormat()

const RING_COLORS: Record<RiskLevel, string> = { low: '#6e8b6a', medium: 'var(--gold)', high: '#b5523f' }
const TONES = { low: 'ok', medium: 'gold', high: 'bad' } as const

const ringStyle = computed(() => ({
  background: `conic-gradient(${RING_COLORS[props.risk]} ${Math.min(100, props.dti * 100)}%, var(--hover) 0)`,
}))
</script>

<template>
  <div class="text-center">
    <div class="mx-auto my-0.5 flex size-[84px] items-center justify-center rounded-full" :style="ringStyle">
      <span class="flex size-[60px] items-center justify-center rounded-full bg-card text-lg font-bold text-ink">
        {{ percent(dti) }}
      </span>
    </div>
    <BaseBadge :tone="TONES[risk]">{{ t(`dashboard.risk.${risk}`) }}</BaseBadge>
  </div>
</template>
