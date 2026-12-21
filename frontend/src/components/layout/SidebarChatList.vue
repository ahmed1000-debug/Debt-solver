<script setup lang="ts">
import { onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute } from 'vue-router'

import { useAdvisorStore } from '@/stores/advisor'

const { t } = useI18n()
const route = useRoute()
const advisor = useAdvisorStore()

onMounted(() => advisor.loadConversations().catch(() => {}))
</script>

<template>
  <nav :aria-label="t('nav.chats')" class="min-h-0 flex-1 overflow-y-auto no-scrollbar">
    <p class="px-2.5 pb-1 pt-4 text-xs text-muted">{{ t('nav.chats') }}</p>
    <p v-if="!advisor.conversations.length" class="px-2.5 py-1 text-xs text-muted">
      {{ t('chat.chatsEmpty') }}
    </p>
    <RouterLink
      v-for="conversation in advisor.conversations"
      :key="conversation.id"
      :to="{ name: 'conversation', params: { id: conversation.id } }"
      :class="[
        'block truncate rounded-lg px-2.5 py-1.5 text-[13px] text-ink2 hover:bg-hover',
        route.params.id === String(conversation.id) && 'bg-active text-ink',
      ]"
    >
      {{ conversation.title }}
    </RouterLink>
  </nav>
</template>
