import { useAdvisorStore } from '@/stores/advisor'
import { useAuthStore } from '@/stores/auth'
import { useDebtsStore } from '@/stores/debts'
import { usePlanStore } from '@/stores/plan'
import { useProfileStore } from '@/stores/profile'

/** Signing out also forgets everything loaded for the previous user. */
export function useSession() {
  function signOut(): void {
    useAuthStore().logout()
    useProfileStore().clear()
    useDebtsStore().clear()
    usePlanStore().clear()
    useAdvisorStore().clear()
  }
  return { signOut }
}
