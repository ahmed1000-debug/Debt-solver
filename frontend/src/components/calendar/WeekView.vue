<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import CalendarEvent from '@/components/calendar/CalendarEvent.vue'
import { useFormat } from '@/composables/useFormat'
import type { ScheduleItem } from '@/types/api'
import { weekDays } from '@/utils/calendar'
import { todayIso } from '@/utils/dates'

const props = defineProps<{
  anchor: string
  weekStart: number
  events: Map<string, ScheduleItem[]>
  rankOf: Map<number, number>
  activeId: number | null
}>()
defineEmits<{ hover: [debtId: number | null] }>()

const { t } = useI18n()
const { date, number, money } = useFormat()
const today = todayIso()
const days = computed(() => weekDays(props.anchor, props.weekStart))
const total = computed(() =>
  days.value.reduce((sum, day) => sum + (props.events.get(day) ?? []).reduce((s, item) => s + item.amount, 0), 0),
)
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl border border-line bg-card">
    <div class="grid flex-1 grid-cols-7 divide-x divide-line rtl:divide-x-reverse">
      <section v-for="day in days" :key="day" class="flex min-w-0 flex-col" :aria-label="date(day, { dateStyle: 'full' })">
        <header class="flex flex-col items-center gap-0.5 border-b border-line py-2">
          <span class="text-xs text-ink2">{{ date(day, { weekday: 'short' }) }}</span>
          <span
            :class="[
              'flex size-7 items-center justify-center rounded-full text-sm font-bold',
              day === today ? 'bg-gold text-[#1b1b1d]' : 'text-ink',
            ]"
          >
            {{ number(Number(day.slice(8))) }}
          </span>
        </header>
        <div :class="['flex flex-1 flex-col gap-1.5 p-1.5', day === today && 'bg-gold-soft/40']">
          <CalendarEvent
            v-for="item in events.get(day) ?? []"
            :key="`${item.debt_id}-${item.due_date}`"
            :item="item"
            :rank="rankOf.get(item.debt_id) ?? 4"
            :active="activeId === item.debt_id"
            @hover="$emit('hover', $event)"
          />
        </div>
      </section>
    </div>
    <footer class="flex items-center justify-between border-t border-line px-3.5 py-2 text-[13px] text-ink2">
      <span>{{ t('calendar.dueThisWeek') }}</span>
      <span class="font-bold text-ink">{{ total ? money(total) : t('calendar.nothing') }}</span>
    </footer>
  </div>
</template>
