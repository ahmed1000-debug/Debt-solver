<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import CalendarToolbar from '@/components/calendar/CalendarToolbar.vue'
import MonthView from '@/components/calendar/MonthView.vue'
import PriorityPanel from '@/components/calendar/PriorityPanel.vue'
import WeekView from '@/components/calendar/WeekView.vue'
import BaseSkeleton from '@/components/ui/BaseSkeleton.vue'
import { useCalendar } from '@/composables/useCalendar'
import { useUiStore } from '@/stores/ui'

const ui = useUiStore()
const cal = useCalendar()
const activeId = ref<number | null>(null)

// Egypt's week starts on Saturday; elsewhere we start on Monday.
const weekStart = computed(() => (ui.locale === 'ar' ? 6 : 1))

onMounted(cal.load)
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col gap-3 overflow-hidden px-3.5 pb-4 pt-3 lg:flex-row">
    <section class="flex min-h-0 min-w-0 flex-1 flex-col gap-3">
      <CalendarToolbar
        v-model:mode="cal.mode.value"
        :anchor="cal.anchor.value"
        :week-start="weekStart"
        @step="cal.step"
        @today="cal.today"
        @jump="cal.jumpToMonth"
      />
      <BaseSkeleton v-if="cal.loading.value" class="min-h-0 flex-1" />
      <WeekView
        v-else-if="cal.mode.value === 'week'"
        :anchor="cal.anchor.value"
        :week-start="weekStart"
        :events="cal.eventsByDay.value"
        :rank-of="cal.rankOf.value"
        :active-id="activeId"
        @hover="activeId = $event"
      />
      <MonthView
        v-else
        :anchor="cal.anchor.value"
        :week-start="weekStart"
        :events="cal.eventsByDay.value"
        :rank-of="cal.rankOf.value"
        :active-id="activeId"
        @hover="activeId = $event"
        @open="cal.openWeekOf"
      />
    </section>
    <PriorityPanel :debts="cal.priority.value" :goal="cal.goal.value" :active-id="activeId" class="max-h-[40%] lg:max-h-none" @hover="activeId = $event" />
  </div>
</template>
