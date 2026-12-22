<script setup lang="ts">
import { IconArrowUp, IconPlayerStop, IconPlus } from '@tabler/icons-vue'
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import AttachmentTile from '@/components/advisor/AttachmentTile.vue'
import GoalPicker from '@/components/advisor/GoalPicker.vue'
import { ACCEPT, useAttachments } from '@/composables/useAttachments'
import type { AttachmentRef, Goal } from '@/types/api'

defineProps<{ streaming: boolean }>()
const goal = defineModel<Goal>('goal', { required: true })
const emit = defineEmits<{ submit: [text: string, files: AttachmentRef[]]; stop: [] }>()

const { t } = useI18n()
const text = ref('')
const input = ref<HTMLInputElement | null>(null)
const picker = ref<HTMLInputElement | null>(null)
const files = useAttachments()

// With files the bar grows into a card (tiles, then text, then controls).
const expanded = computed(() => files.items.value.length > 0)

onMounted(() => input.value?.focus())

function pick() {
  files.add(Array.from(picker.value?.files ?? []))
  if (picker.value) picker.value.value = ''
}

function submit(streaming: boolean) {
  if (streaming) return emit('stop')
  if (files.uploading.value) return
  const attached = files.ready.value
  const value = text.value.trim() || (attached.length ? t('chat.readFiles') : '')
  if (!value) return
  text.value = ''
  files.clear()
  emit('submit', value, attached)
}
</script>

<template>
  <form
    :class="[
      'flex items-center border border-line bg-card focus-within:border-gold',
      expanded ? 'flex-wrap gap-x-2 gap-y-2 rounded-[28px] p-3' : 'gap-2 rounded-full py-2 pe-2 ps-3',
    ]"
    @submit.prevent="submit(streaming)"
  >
    <ul v-if="expanded" class="no-scrollbar flex w-full gap-2 overflow-x-auto" :aria-label="t('chat.attachments')">
      <AttachmentTile v-for="file in files.items.value" :key="file.key" :file="file" @remove="files.remove(file.key)" />
    </ul>
    <input
      ref="input"
      v-model="text"
      type="text"
      :placeholder="t('chat.placeholder')"
      :aria-label="t('chat.placeholder')"
      autocomplete="off"
      :class="['h-9 min-w-0 bg-transparent text-[15px] outline-none', expanded ? 'w-full px-1' : 'flex-1 px-2']"
    />
    <input ref="picker" type="file" multiple :accept="ACCEPT" class="hidden" tabindex="-1" @change="pick" />
    <button
      type="button"
      :class="['flex size-9 shrink-0 items-center justify-center rounded-full text-ink2 hover:bg-hover hover:text-ink', expanded ? 'me-auto' : 'order-first']"
      :aria-label="t('chat.attach')"
      :title="t('chat.attach')"
      @click="picker?.click()"
    >
      <IconPlus :size="22" />
    </button>
    <GoalPicker v-model="goal" />
    <button
      type="submit"
      :disabled="!streaming && files.uploading.value"
      class="flex size-9 shrink-0 items-center justify-center rounded-full bg-gold text-[#14213d] hover:brightness-95 disabled:opacity-50"
      :aria-label="streaming ? t('chat.stop') : t('chat.send')"
    >
      <IconPlayerStop v-if="streaming" :size="18" />
      <IconArrowUp v-else :size="18" />
    </button>
  </form>
</template>
