<script setup lang="ts">
import { computed } from 'vue'

import { useFormat } from '@/composables/useFormat'
import type { ScheduleItem } from '@/types/api'

const props = defineProps<{ item: ScheduleItem; rank: number; active: boolean; compact?: boolean }>()
defineEmits<{ hover: [debtId: number | null] }>()

const { money } = useFormat()
const BARS = ['bg-gold', 'bg-navy', 'bg-ok-fg', 'bg-muted']
const bar = computed(() => BARS[Math.min(props.rank, BARS.length) - 1] ?? BARS[3])
</script>

<template>
  <div
    :class="[
      'flex min-w-0 overflow-hidden rounded-lg text-start transition-colors',
      props.item.overdue ? 'bg-bad-bg' : 'bg-hover',
      active && 'ring-1 ring-gold',
      compact ? 'text-[11px]' : 'text-xs',
    ]"
    :title="`${item.debt_name} · ${money(item.amount)}`"
    @mouseenter="$emit('hover', item.debt_id)"
    @mouseleave="$emit('hover', null)"
  >
    <span :class="['w-1 shrink-0', bar]" />
    <div class="min-w-0 px-2 py-1">
      <p class="truncate font-bold text-ink">{{ item.debt_name }}</p>
      <p v-if="!compact" class="truncate text-ink2">{{ money(item.amount) }}</p>
    </div>
  </div>
</template>
