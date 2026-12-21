<script setup lang="ts">
import { IconCircleCheck } from '@tabler/icons-vue'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import BaseBadge from '@/components/ui/BaseBadge.vue'
import { useFormat } from '@/composables/useFormat'
import type { ScheduleItem } from '@/types/api'
import { daysUntil } from '@/utils/dates'

const props = defineProps<{ items: ScheduleItem[] }>()
defineEmits<{ pay: [debtId: number] }>()

const { t } = useI18n()
const { money } = useFormat()
const MAX_ROWS = 6

function whenText(item: ScheduleItem): string {
  const days = daysUntil(item.due_date)
  if (item.overdue) return t('dashboard.daysLate', { n: Math.abs(days) })
  return days === 0 ? t('dashboard.today') : t('dashboard.inDays', { n: days })
}

const rows = computed(() => props.items.slice(0, MAX_ROWS))
</script>

<template>
  <p v-if="!rows.length" class="py-4 text-sm text-ink2">{{ t('dashboard.nothingDue') }}</p>
  <ul v-else>
    <li v-for="item in rows" :key="`${item.debt_id}-${item.due_date}`" class="flex items-center gap-2.5 border-t border-line py-2 first:border-t-0">
      <div class="min-w-0 flex-1">
        <p class="truncate text-[13px] font-bold text-ink">{{ item.debt_name }}</p>
        <p :class="['text-xs', item.overdue ? 'text-bad-fg' : 'text-ink2']">{{ whenText(item) }}</p>
      </div>
      <BaseBadge :tone="item.overdue ? 'bad' : 'gold'">{{ money(item.amount) }}</BaseBadge>
      <button
        type="button"
        class="flex size-7 items-center justify-center rounded-lg text-ink2 hover:bg-active hover:text-ink"
        :aria-label="`${t('dashboard.pay')}: ${item.debt_name}`"
        @click="$emit('pay', item.debt_id)"
      >
        <IconCircleCheck :size="17" />
      </button>
    </li>
  </ul>
</template>
