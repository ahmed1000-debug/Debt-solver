<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { setUnauthorizedHandler } from '@/api/client'
import ToastStack from '@/components/ui/ToastStack.vue'
import AppLayout from '@/layouts/AppLayout.vue'
import AuthLayout from '@/layouts/AuthLayout.vue'
import { useSession } from '@/composables/useSession'

const route = useRoute()
const router = useRouter()
const { signOut } = useSession()

const layout = computed(() => (route.meta.layout === 'app' ? AppLayout : AuthLayout))

// A rejected token means the session ended: go back to the login page.
setUnauthorizedHandler(() => {
  signOut()
  router.push({ name: 'login' })
})
</script>

<template>
  <component :is="layout"><RouterView /></component>
  <ToastStack />
</template>
