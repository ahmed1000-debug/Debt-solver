import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '@/stores/auth'
import { useProfileStore } from '@/stores/profile'

declare module 'vue-router' {
  interface RouteMeta {
    layout: 'app' | 'auth'
    public?: boolean
    /** The sidebar folds to icons here to leave room for content. */
    compactSidebar?: boolean
  }
}

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: () => import('@/views/LoginView.vue'), meta: { layout: 'auth', public: true } },
    { path: '/onboarding', name: 'onboarding', component: () => import('@/views/OnboardingView.vue'), meta: { layout: 'auth' } },
    { path: '/', name: 'chat', component: () => import('@/views/ChatView.vue'), meta: { layout: 'app' } },
    { path: '/c/:id(\\d+)', name: 'conversation', component: () => import('@/views/ChatView.vue'), meta: { layout: 'app' } },
    { path: '/dashboard', name: 'dashboard', component: () => import('@/views/DashboardView.vue'), meta: { layout: 'app', compactSidebar: true } },
    { path: '/calendar', name: 'calendar', component: () => import('@/views/CalendarView.vue'), meta: { layout: 'app', compactSidebar: true } },
    { path: '/settings', name: 'settings', component: () => import('@/views/SettingsView.vue'), meta: { layout: 'app' } },
    { path: '/:pathMatch(.*)*', redirect: { name: 'chat' } },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  try {
    await auth.bootstrap()
  } catch {
    return to.name === 'login' ? true : { name: 'login' }
  }

  if (to.meta.public) return auth.isAuthenticated && to.name === 'login' ? { name: 'chat' } : true
  if (!auth.isAuthenticated) return { name: 'login' }

  const profile = useProfileStore()
  if (!profile.profile) await profile.fetch().catch(() => {})
  const onboarded = profile.profile?.onboarding_done ?? true
  if (!onboarded && to.name !== 'onboarding') return { name: 'onboarding' }
  if (onboarded && to.name === 'onboarding') return { name: 'chat' }
  return true
})
