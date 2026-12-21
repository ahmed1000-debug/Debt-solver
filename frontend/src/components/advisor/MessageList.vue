<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'

import MessageBubble from '@/components/advisor/MessageBubble.vue'
import type { ChatMessage } from '@/stores/advisor'

const props = defineProps<{ messages: ChatMessage[] }>()
defineEmits<{ confirm: [proposalId: number]; reject: [proposalId: number] }>()

const scroller = ref<HTMLElement | null>(null)
const NEAR_BOTTOM_PX = 120

/** Keep the newest text in view, unless the user scrolled up to read something. */
watch(
  () => props.messages,
  async () => {
    const el = scroller.value
    if (!el) return
    const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < NEAR_BOTTOM_PX
    await nextTick()
    if (nearBottom || props.messages.length <= 2) el.scrollTop = el.scrollHeight
  },
  { deep: true, flush: 'post' },
)
</script>

<template>
  <div ref="scroller" class="no-scrollbar flex flex-col gap-4 overflow-y-auto px-0.5 py-2" aria-live="polite">
    <MessageBubble
      v-for="message in messages"
      :key="message.id"
      :message="message"
      @confirm="$emit('confirm', $event)"
      @reject="$emit('reject', $event)"
    />
  </div>
</template>
