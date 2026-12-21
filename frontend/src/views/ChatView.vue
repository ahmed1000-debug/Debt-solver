<script setup lang="ts">
import { computed, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRoute, useRouter } from 'vue-router'

import ChatComposer from '@/components/advisor/ChatComposer.vue'
import MessageList from '@/components/advisor/MessageList.vue'
import SuggestedPrompts from '@/components/advisor/SuggestedPrompts.vue'
import { useToast } from '@/composables/useToast'
import { useAdvisorStore } from '@/stores/advisor'
import { useAuthStore } from '@/stores/auth'

const { t } = useI18n()
const route = useRoute()
const router = useRouter()
const advisor = useAdvisorStore()
const auth = useAuthStore()
const toast = useToast()

const chatting = computed(() => advisor.messages.length > 0)
const firstName = computed(() => auth.user?.name?.split(' ')[0] ?? '')

/** The address always matches the open chat: /c/<id> for a chat, / for a new one. */
async function syncWithRoute() {
  const id = route.params.id ? Number(route.params.id) : null
  if (id !== null) {
    if (id === advisor.conversationId) return
    try {
      await advisor.open(id)
    } catch {
      toast.show(t('chat.loadFailed'), 'error')
      router.replace({ name: 'chat' })
    }
  } else if (advisor.conversationId !== null) {
    router.replace({ name: 'conversation', params: { id: advisor.conversationId } })
  }
}

watch(() => route.fullPath, syncWithRoute, { immediate: true })
watch(
  () => advisor.conversationId,
  (id) => {
    if (id !== null && route.name === 'chat') router.replace({ name: 'conversation', params: { id } })
  },
)
</script>

<template>
  <div :class="['flex min-h-0 flex-1 flex-col items-center px-5 pb-4', !chatting && 'justify-center gap-6']">
    <h1 v-if="!chatting" class="text-center text-[32px] font-bold text-ink">
      {{ t('chat.greeting', { name: firstName }) }}
    </h1>
    <MessageList
      v-else
      :messages="advisor.messages"
      class="min-h-0 w-full max-w-[640px] flex-1"
      @confirm="advisor.confirm"
      @reject="advisor.reject"
    />
    <ChatComposer
      v-model:goal="advisor.goal"
      :streaming="advisor.streaming"
      :class="['w-full max-w-[640px]', chatting && 'mt-2']"
      @submit="advisor.send"
      @stop="advisor.cancel"
    />
    <div v-if="!chatting" class="w-full max-w-[640px]"><SuggestedPrompts @pick="advisor.send" /></div>
  </div>
</template>
