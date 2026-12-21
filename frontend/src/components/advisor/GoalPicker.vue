<script setup lang="ts">
import { IconCheck, IconChevronDown, IconChevronUp } from '@tabler/icons-vue'
import { ref } from 'vue'
import { useI18n } from 'vue-i18n'

import { useClickOutside } from '@/composables/useClickOutside'
import type { Goal } from '@/types/api'

defineProps<{ modelValue: Goal }>()
const emit = defineEmits<{ 'update:modelValue': [goal: Goal] }>()

const { t } = useI18n()
const open = ref(false)
const root = ref<HTMLElement | null>(null)
const goals: Goal[] = ['cheapest', 'fastest']

useClickOutside(root, () => (open.value = false))

function choose(goal: Goal) {
  emit('update:modelValue', goal)
  open.value = false
}
</script>

<template>
  <div ref="root" class="relative">
    <!-- Plain text until it is opened: only the open state is highlighted. -->
    <button
      type="button"
      aria-haspopup="menu"
      :aria-expanded="open"
      :aria-label="t('goal.label')"
      :class="[
        'flex items-center gap-1.5 whitespace-nowrap rounded-full px-3.5 py-1.5 text-sm',
        open ? 'bg-active text-ink' : 'text-ink2 hover:text-ink',
      ]"
      @click="open = !open"
    >
      {{ t(`goal.${modelValue}.title`) }}
      <component :is="open ? IconChevronUp : IconChevronDown" :size="16" />
    </button>

    <div
      v-if="open"
      role="menu"
      class="absolute bottom-full end-0 z-10 mb-3 w-[270px] rounded-[20px] border border-line bg-card p-2 shadow-lg"
    >
      <button
        v-for="goal in goals"
        :key="goal"
        type="button"
        role="menuitemradio"
        :aria-checked="modelValue === goal"
        class="flex w-full items-center gap-3.5 rounded-xl px-3 py-2.5 text-start hover:bg-hover"
        @click="choose(goal)"
      >
        <span class="w-5 shrink-0">
          <IconCheck v-if="modelValue === goal" :size="18" class="text-ink" />
        </span>
        <span>
          <span class="block text-sm font-bold text-ink">{{ t(`goal.${goal}.title`) }}</span>
          <span class="block text-[13px] text-muted">{{ t(`goal.${goal}.sub`) }}</span>
        </span>
      </button>
    </div>
  </div>
</template>
