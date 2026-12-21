<script setup lang="ts">
import { computed, watch } from 'vue'
import { useRoute } from 'vue-router'

import AppSidebar from '@/components/layout/AppSidebar.vue'
import TopBar from '@/components/layout/TopBar.vue'
import { useMediaQuery } from '@/composables/useMediaQuery'
import { useAdvisorStore } from '@/stores/advisor'
import { useUiStore } from '@/stores/ui'

const route = useRoute()
const ui = useUiStore()
const advisor = useAdvisorStore()
const narrow = useMediaQuery('(max-width: 767px)')

// Phones always get the icon rail; wider screens can fold it by hand.
const collapsed = computed(() => ui.sidebarCollapsed || narrow.value)
const toggleSidebar = () => {
  if (!narrow.value) ui.sidebarCollapsed = !ui.sidebarCollapsed
}

watch(() => route.name, () => (ui.sidebarCollapsed = !!route.meta.compactSidebar), { immediate: true })

// The first-message screen gets a soft gold glow; the dashboard sits on a warm canvas.
const background = computed(() => {
  if (route.name === 'dashboard') return 'bg-canvas'
  const firstScreen = route.name === 'chat' && advisor.messages.length === 0
  return firstScreen ? 'gold-glow bg-page' : 'bg-page'
})
</script>

<template>
  <div class="flex h-dvh overflow-hidden bg-page text-ink">
    <AppSidebar :collapsed="collapsed" @toggle="toggleSidebar" />
    <main :class="['flex min-h-0 min-w-0 flex-1 flex-col', background]">
      <div class="flex flex-none justify-end px-5 pt-3"><TopBar /></div>
      <div class="flex min-h-0 flex-1 flex-col"><slot /></div>
    </main>
  </div>
</template>
