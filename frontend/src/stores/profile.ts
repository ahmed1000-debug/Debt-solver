import { defineStore } from 'pinia'
import { ref } from 'vue'

import { profileApi } from '@/api/profile'
import type { Profile, ProfileIn } from '@/types/api'

export const useProfileStore = defineStore('profile', () => {
  const profile = ref<Profile | null>(null)
  const loading = ref(false)

  async function fetch(): Promise<Profile> {
    loading.value = true
    try {
      profile.value = await profileApi.get()
      return profile.value
    } finally {
      loading.value = false
    }
  }

  async function save(data: ProfileIn): Promise<Profile> {
    profile.value = await profileApi.save({ onboarding_done: true, ...data })
    return profile.value
  }

  function clear(): void {
    profile.value = null
  }

  return { profile, loading, fetch, save, clear }
})
