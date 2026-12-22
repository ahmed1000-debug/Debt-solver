<script setup lang="ts">
import { computed } from 'vue'

import CalendarEvent from '@/components/calendar/CalendarEvent.vue'
import { useFormat } from '@/composables/useFormat'
import type { ScheduleItem } from '@/types/api'
import { monthWeeks, weekDays } from '@/utils/calendar'
import { todayIso } from '@/utils/dates'

const props = defineProps<{
  anchor: string
  weekStart: number
  events: Map<string, ScheduleItem[]>
  rankOf: Map<number, number>
  activeId: number | null
}>()
defineEmits<{ hover: [debtId: number | null]; open: [iso: string] }>()

const { date, number } = useFormat()
const today = todayIso()
const MAX_CHIPS = 2
const header = computed(() => weekDays(props.anchor, props.weekStart))
const weeks = computed(() => monthWeeks(props.anchor, props.weekStart))
const inMonth = (day: string) => day.slice(0, 7) === props.anchor.slice(0, 7)
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col overflow-hidden rounded-2xl border border-line bg-card">
    <div class="grid grid-cols-7 border-b border-line">
      <span v-for="day in header" :key="day" class="py-2 text-center text-xs text-ink2">
        {{ date(day, { weekday: 'short' }) }}
      </span>
    </div>
    <div class="grid min-h-0 flex-1 divide-y divide-line" :style="{ gridTemplateRows: `repeat(${weeks.length}, minmax(0, 1fr))` }">
      <div v-for="week in weeks" :key="week[0]" class="grid min-h-0 grid-cols-7 divide-x divide-line rtl:divide-x-reverse">
        <button
          v-for="day in week"
          :key="day"
          type="button"
          :class="['flex min-h-0 min-w-0 flex-col gap-1 p-1 text-start hover:bg-hover/60', !inMonth(day) && 'opacity-40']"
          @click="$emit('open', day)"
        >
          <span
            :class="[
              'flex size-6 items-center justify-center self-start rounded-full text-xs font-bold',
              day === today ? 'bg-gold text-[#1b1b1d]' : 'text-ink',
            ]"
          >
            {{ number(Number(day.slice(8))) }}
          </span>
          <CalendarEvent
            v-for="item in (events.get(day) ?? []).slice(0, MAX_CHIPS)"
            :key="`${item.debt_id}-${item.due_date}`"
            :item="item"
            :rank="rankOf.get(item.debt_id) ?? 4"
            :active="activeId === item.debt_id"
            compact
            @hover="$emit('hover', $event)"
          />
          <span v-if="(events.get(day)?.length ?? 0) > MAX_CHIPS" class="px-1 text-[11px] text-ink2">
            +{{ number((events.get(day)?.length ?? 0) - MAX_CHIPS) }}
          </span>
        </button>
      </div>
    </div>
  </div>
</template>
