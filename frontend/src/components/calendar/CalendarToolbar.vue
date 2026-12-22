<script setup lang="ts">
import { IconChevronLeft, IconChevronRight } from '@tabler/icons-vue'
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import MonthJump from '@/components/calendar/MonthJump.vue'
import SegmentedControl from '@/components/ui/SegmentedControl.vue'
import { useFormat } from '@/composables/useFormat'
import type { CalendarMode } from '@/composables/useCalendar'
import { addDays, startOfWeek } from '@/utils/calendar'

const props = defineProps<{ anchor: string; weekStart: number }>()
const mode = defineModel<CalendarMode>('mode', { required: true })
defineEmits<{ step: [direction: 1 | -1]; today: []; jump: [iso: string] }>()

const { t } = useI18n()
const { monthYear } = useFormat()

const title = computed(() => {
  if (mode.value === 'month') return monthYear(props.anchor)
  const first = startOfWeek(props.anchor, props.weekStart)
  const last = addDays(first, 6)
  return first.slice(0, 7) === last.slice(0, 7) ? monthYear(first) : `${monthYear(first)} – ${monthYear(last)}`
})
const modes = computed(() => [
  { value: 'week' as const, label: t('calendar.week') },
  { value: 'month' as const, label: t('calendar.month') },
])
</script>

<template>
  <header class="flex flex-wrap items-center gap-2">
    <MonthJump :anchor="anchor" @jump="$emit('jump', $event)">{{ title }}</MonthJump>
    <div class="ms-auto flex items-center gap-2">
      <SegmentedControl v-model="mode" :options="modes" :label="t('calendar.view')" />
      <button type="button" class="rounded-lg bg-hover px-3 py-1.5 text-[13px] text-ink hover:bg-active" @click="$emit('today')">
        {{ t('calendar.today') }}
      </button>
      <div class="flex">
        <button type="button" class="rounded-md p-1.5 text-ink2 hover:bg-hover" :aria-label="t('calendar.prev')" @click="$emit('step', -1)">
          <IconChevronLeft :size="18" class="rtl:-scale-x-100" />
        </button>
        <button type="button" class="rounded-md p-1.5 text-ink2 hover:bg-hover" :aria-label="t('calendar.next')" @click="$emit('step', 1)">
          <IconChevronRight :size="18" class="rtl:-scale-x-100" />
        </button>
      </div>
    </div>
  </header>
</template>
