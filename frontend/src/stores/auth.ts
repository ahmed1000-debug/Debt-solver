import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { authApi } from '@/api/auth'
import { ApiError, tokenStore } from '@/api/client'
import type { TokenOut, User } from '@/types/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const ready = ref(false)
  const isAuthenticated = computed(() => user.value !== null)

  /** Find out who is signed in. With the backend's AUTH_DISABLED switch on, this works
   * without a token and returns the demo user. */
  async function bootstrap(): Promise<void> {
    if (ready.value) return
    try {
      user.value = await authApi.me()
    } catch (error) {
      if (!(error instanceof ApiError) || error.status !== 401) throw error
      tokenStore.clear()
      user.value = null
    }
    ready.value = true
  }

  function accept(result: TokenOut): void {
    tokenStore.set(result.access_token)
    user.value = result.user
  }

  async function login(email: string, password: string): Promise<void> {
    accept(await authApi.login(email, password))
  }

  async function register(email: string, password: string, name: string): Promise<void> {
    accept(await authApi.register(email, password, name))
  }

  function logout(): void {
    tokenStore.clear()
    user.value = null
  }

  return { user, ready, isAuthenticated, bootstrap, login, register, logout }
})
