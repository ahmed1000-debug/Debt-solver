<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'

import MessageBubble from '@/components/advisor/MessageBubble.vue'
import type { ChatMessage } from '@/stores/advisor'

const props = defineProps<{ messages: ChatMessage[] }>()
defineEmits<{ confirm: [proposalId: number]; reject: [proposalId: number] }>()

const scroller = ref<HTMLElement | null>(null)
const rows = ref<HTMLElement[]>([])
const GAP_PX = 16
const TOP_PAD_PX = 8
// Room under the newest question so it can sit at the top while the answer fills in.
const roomBelow = ref(0)

const GLIDE_MS = 900
const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2)

/** Scroll gently (the browser's own smooth scroll is too quick to notice). */
function glideTo(el: HTMLElement, top: number): void {
  const from = el.scrollTop
  const distance = top - from
  if (Math.abs(distance) < 2 || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    el.scrollTop = top
    return
  }
  const start = performance.now()
  const step = (now: number) => {
    const progress = Math.min(1, (now - start) / GLIDE_MS)
    el.scrollTop = from + distance * easeInOut(progress)
    if (progress < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

/**
 * A new turn glides so the question sits at the top and the answer starts right under
 * it; the page does not chase the streaming text, so reading starts from the top.
 * A loaded conversation just opens at its end.
 */
watch(
  () => props.messages.length,
  async () => {
    const el = scroller.value
    const last = props.messages[props.messages.length - 1]
    if (!el || !last) return
    await nextTick()
    const question = rows.value[props.messages.length - 2]
    if (last.streaming && question) {
      roomBelow.value = Math.max(0, el.clientHeight - question.offsetHeight - GAP_PX)
      await nextTick()
      glideTo(el, question.offsetTop - TOP_PAD_PX)
    } else {
      roomBelow.value = 0
      el.scrollTop = el.scrollHeight
    }
  },
  { flush: 'post' },
)
</script>

<template>
  <div ref="scroller" class="no-scrollbar relative flex flex-col gap-4 overflow-y-auto px-0.5 py-2" aria-live="polite">
    <div
      v-for="(message, i) in messages"
      :key="message.id"
      :ref="(el) => { if (el) rows[i] = el as HTMLElement }"
      :style="i === messages.length - 1 && roomBelow ? { minHeight: `${roomBelow}px` } : undefined"
    >
      <MessageBubble :message="message" @confirm="$emit('confirm', $event)" @reject="$emit('reject', $event)" />
    </div>
  </div>
</template>
