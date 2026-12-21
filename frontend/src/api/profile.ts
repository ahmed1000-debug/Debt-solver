import { api } from '@/api/client'
import type { Profile, ProfileIn } from '@/types/api'

export const profileApi = {
  get: () => api.get<Profile>('/profile'),
  save: (profile: ProfileIn) => api.put<Profile>('/profile', profile),
}
