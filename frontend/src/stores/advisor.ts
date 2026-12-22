import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { advisorApi } from '@/api/advisor'
import { ApiError } from '@/api/client'
import { useDebtsStore } from '@/stores/debts'
import { useProfileStore } from '@/stores/profile'
import type { AttachmentRef, ConversationSummary, Goal, Proposal } from '@/types/api'

export type ProposalStatus = 'pending' | 'working' | 'confirmed' | 'rejected' | 'failed'

export interface ProposalState {
  proposal: Proposal
  status: ProposalStatus
}

export interface ChatMessage {
  id: number
  role: 'user' | 'assistant'
  text: string
  tools: string[]
  proposals: ProposalState[]
  streaming: boolean
  failed: boolean
  attachments: AttachmentRef[]
}

let nextMessageId = 1

function newMessage(role: ChatMessage['role'], text = ''): ChatMessage {
  return { id: nextMessageId++, role, text, tools: [], proposals: [], streaming: false, failed: false, attachments: [] }
}

export const useAdvisorStore = defineStore('advisor', () => {
  const conversations = ref<ConversationSummary[]>([])
  const conversationId = ref<number | null>(null)
  const messages = ref<ChatMessage[]>([])
  const streaming = ref(false)
  const goalOverride = ref<Goal | null>(null)
  let controller: AbortController | null = null

  const profile = useProfileStore()
  const goal = computed<Goal>({
    get: () => goalOverride.value ?? profile.profile?.goal ?? 'cheapest',
    set: (value) => (goalOverride.value = value),
  })

  async function loadConversations(): Promise<void> {
    conversations.value = await advisorApi.conversations()
  }

  /** Show a freshly written title at once; the list refetch that follows confirms it. */
  function renameConversation(id: number, title: string): void {
    const known = conversations.value.find((conversation) => conversation.id === id)
    if (known) known.title = title
  }

  function reset(): void {
    cancel()
    conversationId.value = null
    messages.value = []
  }

  async function open(id: number): Promise<void> {
    cancel()
    const stored = await advisorApi.history(id)
    conversationId.value = id
    messages.value = stored.map((m) => {
      const message = newMessage(m.role, m.content)
      message.attachments = m.attachments ?? []
      return message
    })
  }

  function cancel(): void {
    controller?.abort()
    controller = null
  }

  /** Send a question and fill in the assistant's reply as it streams. */
  async function send(text: string, files: AttachmentRef[] = []): Promise<void> {
    const question = text.trim()
    if (!question || streaming.value) return

    const asked = newMessage('user', question)
    asked.attachments = files
    messages.value.push(asked)
    const reply = newMessage('assistant')
    reply.streaming = true
    messages.value.push(reply)
    const live = messages.value[messages.value.length - 1]

    streaming.value = true
    controller = new AbortController()
    try {
      for await (const event of advisorApi.chat(
        {
          conversation_id: conversationId.value ?? undefined,
          message: question,
          attachment_ids: files.map((file) => file.id),
          goal: goal.value,
        },
        controller.signal,
      )) {
        if (event.event === 'token') live.text += event.data.text
        else if (event.event === 'tool') live.tools.push(event.data.name)
        else if (event.event === 'proposal')
          live.proposals.push({ proposal: event.data, status: 'pending' })
        else if (event.event === 'error') live.failed = true
        else if (event.event === 'done') {
          conversationId.value = event.data.conversation_id
          if (event.data.title) renameConversation(event.data.conversation_id, event.data.title)
        }
      }
    } catch (error) {
      const stopped = error instanceof DOMException && error.name === 'AbortError'
      if (!stopped) live.failed = true
      if (error instanceof ApiError && error.status === 401) throw error
    } finally {
      live.streaming = false
      streaming.value = false
      controller = null
      loadConversations().catch(() => {})
    }
  }

  function setStatus(proposalId: number, status: ProposalStatus): void {
    for (const message of messages.value)
      for (const item of message.proposals)
        if (item.proposal.id === proposalId) item.status = status
  }

  async function confirm(proposalId: number): Promise<void> {
    setStatus(proposalId, 'working')
    try {
      await advisorApi.confirm(proposalId)
      setStatus(proposalId, 'confirmed')
      await Promise.all([useDebtsStore().fetch(), profile.fetch()])
    } catch {
      setStatus(proposalId, 'failed')
    }
  }

  async function reject(proposalId: number): Promise<void> {
    setStatus(proposalId, 'working')
    try {
      await advisorApi.reject(proposalId)
      setStatus(proposalId, 'rejected')
    } catch {
      setStatus(proposalId, 'failed')
    }
  }

  function clear(): void {
    reset()
    conversations.value = []
    goalOverride.value = null
  }

  return {
    conversations, conversationId, messages, streaming, goal,
    loadConversations, open, reset, cancel, send, confirm, reject, clear,
  }
})
