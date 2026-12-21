<script setup lang="ts">
import { IconArrowUp, IconPlayerStop } from '@tabler/icons-vue'
import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import GoalPicker from '@/components/advisor/GoalPicker.vue'
import type { Goal } from '@/types/api'

defineProps<{ streaming: boolean }>()
const goal = defineModel<Goal>('goal', { required: true })
const emit = defineEmits<{ submit: [text: string]; stop: [] }>()

const { t } = useI18n()
const text = ref('')
const input = ref<HTMLInputElement | null>(null)

onMounted(() => input.value?.focus())

function submit(streaming: boolean) {
  if (streaming) return emit('stop')
  const value = text.value.trim()
  if (!value) return
  text.value = ''
  emit('submit', value)
}
</script>

<template>
  <form
    class="flex items-center gap-2 rounded-full border border-line bg-card py-2 pe-2 ps-5 focus-within:border-gold"
    @submit.prevent="submit(streaming)"
  >
    <input
      ref="input"
      v-model="text"
      type="text"
      :placeholder="t('chat.placeholder')"
      :aria-label="t('chat.placeholder')"
      autocomplete="off"
      class="h-9 min-w-0 flex-1 bg-transparent text-[15px] outline-none"
    />
    <GoalPicker v-model="goal" />
    <button
      type="submit"
      class="flex size-9 shrink-0 items-center justify-center rounded-full bg-gold text-[#14213d] hover:brightness-95"
      :aria-label="streaming ? t('chat.stop') : t('chat.send')"
    >
      <IconPlayerStop v-if="streaming" :size="18" />
      <IconArrowUp v-else :size="18" />
    </button>
  </form>
</template>
