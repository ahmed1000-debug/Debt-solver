<script setup lang="ts">
import { IconChevronDown, IconChevronLeft, IconChevronRight } from '@tabler/icons-vue'
import { computed, ref } from 'vue'

import { useClickOutside } from '@/composables/useClickOutside'
import { useFormat } from '@/composables/useFormat'
import { parseIso } from '@/utils/calendar'

const props = defineProps<{ anchor: string }>()
const emit = defineEmits<{ jump: [iso: string] }>()

const { date } = useFormat()
const root = ref<HTMLElement | null>(null)
const open = ref(false)
const year = ref(parseIso(props.anchor).getFullYear())
useClickOutside(root, () => (open.value = false))

const months = computed(() =>
  Array.from({ length: 12 }, (_, i) => ({
    index: i,
    label: date(`${year.value}-${String(i + 1).padStart(2, '0')}-01`, { month: 'short' }),
  })),
)
const current = computed(() => parseIso(props.anchor))

function toggle() {
  open.value = !open.value
  if (open.value) year.value = current.value.getFullYear()
}
function pick(month: number) {
  emit('jump', `${year.value}-${String(month + 1).padStart(2, '0')}-01`)
  open.value = false
}
</script>

<template>
  <div ref="root" class="relative">
    <button
      type="button"
      class="flex items-center gap-1.5 rounded-lg px-2 py-1.5 text-2xl font-bold text-ink hover:bg-hover"
      :aria-expanded="open"
      @click="toggle"
    >
      <slot />
      <IconChevronDown :size="18" class="text-ink2" aria-hidden="true" />
    </button>
    <div v-if="open" class="absolute start-0 top-full z-20 mt-1 w-64 rounded-2xl border border-line bg-card p-3 shadow-lg">
      <div class="mb-2 flex items-center justify-between">
        <button type="button" class="rounded-md p-1 hover:bg-hover" @click="year--"><IconChevronLeft :size="16" class="rtl:-scale-x-100" /></button>
        <span class="text-sm font-bold text-ink">{{ year }}</span>
        <button type="button" class="rounded-md p-1 hover:bg-hover" @click="year++"><IconChevronRight :size="16" class="rtl:-scale-x-100" /></button>
      </div>
      <div class="grid grid-cols-3 gap-1">
        <button
          v-for="month in months"
          :key="month.index"
          type="button"
          :class="[
            'rounded-lg py-1.5 text-sm hover:bg-hover',
            year === current.getFullYear() && month.index === current.getMonth() ? 'bg-active font-bold text-ink' : 'text-ink2',
          ]"
          @click="pick(month.index)"
        >
          {{ month.label }}
        </button>
      </div>
    </div>
  </div>
</template>
