<script setup lang="ts">
import { IconStar } from '@tabler/icons-vue'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import type { PayoffResult, Strategy } from '@/types/api'

const props = defineProps<{ avalanche: PayoffResult; snowball: PayoffResult; recommended: Strategy }>()
const { t } = useI18n()

const rows = computed(() => {
  const widest = Math.max(props.avalanche.total_interest, props.snowball.total_interest, 1)
  return ([
    { key: 'avalanche', result: props.avalanche, color: 'bg-navy' },
    { key: 'snowball', result: props.snowball, color: 'bg-gold' },
  ] as const).map((row) => ({ ...row, width: Math.max(4, (row.result.total_interest / widest) * 100) }))
})
</script>

<template>
  <div class="flex flex-col gap-2">
    <div v-for="row in rows" :key="row.key">
      <div class="flex justify-between text-xs text-ink">
        <span class="flex items-center gap-1">
          {{ t(`dashboard.order.${row.key}`) }}
          <IconStar v-if="recommended === row.key" :size="13" class="text-gold" :aria-label="t('dashboard.bestForYou')" />
        </span>
        <span class="text-ink2">{{ t('common.monthsShort', { n: row.result.months_to_debt_free }) }}</span>
      </div>
      <div class="mt-1 h-2 overflow-hidden rounded bg-hover">
        <div :class="['h-full rounded', row.color]" :style="{ width: `${row.width}%` }" />
      </div>
    </div>
  </div>
</template>
