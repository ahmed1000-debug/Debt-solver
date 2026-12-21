<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'

import ProposalCard from '@/components/advisor/ProposalCard.vue'
import ToolChip from '@/components/advisor/ToolChip.vue'
import type { ChatMessage } from '@/stores/advisor'
import { renderMarkdown } from '@/utils/markdown'

const props = defineProps<{ message: ChatMessage }>()
defineEmits<{ confirm: [proposalId: number]; reject: [proposalId: number] }>()

const { t } = useI18n()
const html = computed(() => renderMarkdown(props.message.text))
const waiting = computed(() => props.message.streaming && !props.message.text)
</script>

<template>
  <div v-if="message.role === 'user'" class="flex justify-end">
    <p dir="auto" class="max-w-[80%] rounded-[18px] bg-active px-3.5 py-2 leading-relaxed text-ink">
      {{ message.text }}
    </p>
  </div>

  <div v-else class="max-w-[92%] text-[15px] leading-[1.75] text-ink">
    <div v-if="message.tools.length" class="mb-1.5 flex flex-wrap gap-1.5">
      <ToolChip v-for="(name, i) in message.tools" :key="`${name}-${i}`" :name="name" />
    </div>
    <div v-if="waiting" class="flex gap-1 py-2" :aria-label="t('common.loading')" role="status">
      <span v-for="n in 3" :key="n" class="size-1.5 animate-pulse rounded-full bg-muted" :style="{ animationDelay: `${n * 150}ms` }" />
    </div>
    <!-- Escaped by renderMarkdown before it becomes HTML. -->
    <div v-else-if="message.text" dir="auto" class="chat-md" v-html="html" />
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
