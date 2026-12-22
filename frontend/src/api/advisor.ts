import { api, streamSse } from '@/api/client'
import type { AttachmentRef, ChatEvent, ChatRequest, ConversationSummary, StoredMessage } from '@/types/api'

export const advisorApi = {
  /** Streams the assistant's answer as events. Cancel it with the AbortSignal. */
  chat: (request: ChatRequest, signal?: AbortSignal) =>
    streamSse('/advisor/chat', request, signal) as AsyncGenerator<ChatEvent>,
  uploadFile: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.upload<AttachmentRef>('/advisor/attachments', form)
  },
  removeFile: (id: number) => api.delete(`/advisor/attachments/${id}`),
  conversations: () => api.get<ConversationSummary[]>('/advisor/conversations'),
  history: (id: number) => api.get<StoredMessage[]>(`/advisor/conversations/${id}`),
  confirm: (proposalId: number) => api.post<unknown>(`/advisor/proposals/${proposalId}/confirm`),
  reject: (proposalId: number) => api.post<void>(`/advisor/proposals/${proposalId}/reject`),
}
