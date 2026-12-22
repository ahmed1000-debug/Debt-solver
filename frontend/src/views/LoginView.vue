<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import SegmentedControl from '@/components/ui/SegmentedControl.vue'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useAuthStore } from '@/stores/auth'

// The account created by the backend's seed command.
const DEMO_EMAIL = 'demo@debtsolver.dev'
const DEMO_PASSWORD = 'demo1234'
const MIN_PASSWORD_LENGTH = 8

const { t } = useI18n()
const router = useRouter()
const auth = useAuthStore()
const messageFor = useErrorMessage()

const mode = ref<'login' | 'register'>('login')
const registering = computed(() => mode.value === 'register')
const modes = computed(() => [
  { value: 'login' as const, label: t('auth.login') },
  { value: 'register' as const, label: t('auth.register') },
])
const form = reactive({ name: '', email: '', password: '' })
const errors = ref<Partial<Record<'name' | 'email' | 'password', string>>>({})
const formError = ref('')
const busy = ref(false)


function validate(): boolean {
  const found: typeof errors.value = {}
  if (registering.value && !form.name.trim()) found.name = t('auth.errName')
  if (!/^\S+@\S+\.\S+$/.test(form.email)) found.email = t('auth.errEmail')
  if (registering.value && form.password.length < MIN_PASSWORD_LENGTH) found.password = t('auth.errPassword')
  if (!registering.value && !form.password) found.password = t('auth.errPassword')
  errors.value = found
  return Object.keys(found).length === 0
}

async function run(action: () => Promise<void>) {
  busy.value = true
  formError.value = ''
  try {
    await action()
    await router.push({ name: 'chat' })
  } catch (error) {
    formError.value = messageFor(error)
  } finally {
    busy.value = false
  }
}

function submit() {
  if (!validate()) return
  run(() =>
    registering.value
      ? auth.register(form.email, form.password, form.name.trim())
      : auth.login(form.email, form.password),
  )
}

const useDemo = () => run(() => auth.login(DEMO_EMAIL, DEMO_PASSWORD))
</script>

<template>
  <form novalidate class="flex flex-col gap-3.5" @submit.prevent="submit">
    <SegmentedControl v-model="mode" :options="modes" :label="t('auth.login')" class="mb-1 w-full [&>button]:flex-1" />
    <BaseInput v-if="registering" v-model="form.name" :label="t('auth.name')" autocomplete="name" :error="errors.name" />
    <BaseInput v-model="form.email" type="email" :label="t('auth.email')" autocomplete="email" :error="errors.email" />
    <BaseInput v-model="form.password" type="password" :label="t('auth.password')" :autocomplete="registering ? 'new-password' : 'current-password'" :error="errors.password" />
    <p v-if="formError" class="text-sm text-bad-fg" role="alert">{{ formError }}</p>
    <BaseButton type="submit" variant="primary" block :loading="busy">{{ t(registering ? 'auth.register' : 'auth.login') }}</BaseButton>
    <button type="button" class="text-center text-sm text-ink2 hover:text-ink" :disabled="busy" @click="useDemo">
      {{ t('auth.demo') }}
    </button>
  </form>
</template>
