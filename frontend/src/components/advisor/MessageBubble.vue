<script setup lang="ts">
import { IconChevronRight, IconPaperclip } from '@tabler/icons-vue'
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import ProposalCard from '@/components/advisor/ProposalCard.vue'
import DuckMascot from '@/components/advisor/DuckMascot.vue'
import ToolStep from '@/components/advisor/ToolStep.vue'
import type { ChatMessage } from '@/stores/advisor'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{ message: ChatMessage }>()
defineEmits<{ confirm: [proposalId: number]; reject: [proposalId: number] }>()

const { t } = useI18n()
const html = computed(() => renderMarkdown(props.message.text))
const waiting = computed(() => props.message.streaming && !props.message.text)
// Once the answer is typing, the finished checks fold into a one-line summary.
const folded = computed(() => props.message.tools.length > 0 && !waiting.value)
const open = ref(false)
</script>

<template>
  <div v-if="message.role === 'user'" class="flex flex-col items-end gap-1.5">
    <ul v-if="message.attachments.length" class="flex max-w-[80%] flex-wrap justify-end gap-1.5">
      <li
        v-for="file in message.attachments"
        :key="file.id"
        class="flex max-w-[200px] items-center gap-1 rounded-full bg-hover px-2.5 py-1 text-xs text-ink2"
      >
        <IconPaperclip :size="13" class="shrink-0" aria-hidden="true" />
        <span class="truncate" dir="auto">{{ file.filename }}</span>
      </li>
    </ul>
    <p dir="auto" class="max-w-[80%] rounded-[18px] bg-active px-3.5 py-2 leading-relaxed text-ink">
      {{ message.text }}
    </p>
  </div>

  <div v-else class="max-w-[92%] text-[15px] leading-[1.75] text-ink">
    <ul v-if="!folded && (message.tools.length || waiting)" class="mb-1 flex flex-col" :aria-label="t('chat.steps')">
      <ToolStep v-for="(name, i) in message.tools" :key="`${name}-${i}`" :name="name" />
      <li v-if="waiting" class="flex items-center gap-2 text-[13px] text-muted" role="status">
        <DuckMascot />
        {{ t('chat.working') }}
      </li>
    </ul>
    <div v-else-if="folded" class="mb-2">
      <button
        type="button"
        class="flex items-center gap-1 text-[13px] text-muted hover:text-ink2"
        :aria-expanded="open"
        @click="open = !open"
      >
        {{ t('chat.checks', message.tools.length) }}
        <IconChevronRight :size="14" :class="['transition-transform rtl:-scale-x-100', open && 'rotate-90 rtl:rotate-90']" aria-hidden="true" />
      </button>
      <ul v-if="open" class="mt-1.5 divide-y divide-line overflow-hidden rounded-xl border border-line">
        <ToolStep v-for="(name, i) in message.tools" :key="`${name}-${i}`" :name="name" plain class="px-3 py-1.5" />
      </ul>
    </div>
    <!-- Escaped by renderMarkdown before it becomes HTML. -->
    <div v-if="message.text" dir="auto" class="chat-md" v-html="html" />
    <p v-if="message.failed" class="mt-1 text-sm text-bad-fg" role="alert">{{ t('chat.failed') }}</p>
    <ProposalCard
      v-for="item in message.proposals"
      :key="item.proposal.id"
      :state="item"
      @confirm="$emit('confirm', item.proposal.id)"
      @reject="$emit('reject', item.proposal.id)"
    />
  </div>
</template>

<style scoped>
.chat-md :deep(p) { margin: 0 0 0.6em; }
.chat-md :deep(p:last-child) { margin-bottom: 0; }
.chat-md :deep(ul), .chat-md :deep(ol) { margin: 0 0 0.6em; padding-inline-start: 1.3em; }
.chat-md :deep(ul) { list-style: disc; }
.chat-md :deep(ol) { list-style: decimal; }
.chat-md :deep(strong) { font-weight: 700; }
.chat-md :deep(h4) { margin: 0.9em 0 0.3em; font-weight: 700; }
.chat-md :deep(hr) { margin: 0.8em 0; border: 0; border-top: 1px solid var(--line); }
</style>
