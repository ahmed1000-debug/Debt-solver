import { api } from '@/api/client'
import type { TokenOut, User } from '@/types/api'

export const authApi = {
  register: (email: string, password: string, name: string) =>
    api.post<TokenOut>('/auth/register', { email, password, name }),
  login: (email: string, password: string) => api.post<TokenOut>('/auth/login', { email, password }),
  me: () => api.get<User>('/auth/me'),
}
