<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import SegmentedControl from '@/components/ui/SegmentedControl.vue'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useSession } from '@/composables/useSession'
import { useAuthStore } from '@/stores/auth'
import { useToast } from '@/composables/useToast'
import { useProfileStore } from '@/stores/profile'
import { useUiStore } from '@/stores/ui'
import type { Goal, Locale } from '@/types/api'
import type { Theme } from '@/stores/ui'

const { t } = useI18n()
const router = useRouter()
const ui = useUiStore()
const profile = useProfileStore()
const auth = useAuthStore()
const toast = useToast()
const messageFor = useErrorMessage()
const { signOut } = useSession()

const form = reactive({ income: '', essentials: '', goal: 'cheapest' as Goal })
const errors = ref<{ income?: string; essentials?: string }>({})
const busy = ref(false)

const themes = computed<{ value: Theme; label: string }[]>(() => [
  { value: 'light', label: t('theme.light') },
  { value: 'dark', label: t('theme.dark') },
])
const languages: { value: Locale; label: string }[] = [
  { value: 'ar', label: 'العربية' },
  { value: 'en', label: 'English' },
]
const goals = computed(() => (['cheapest', 'fastest'] as Goal[]).map((value) => ({ value, label: t(`goal.${value}.title`) })))

function fill() {
  if (!profile.profile) return
  form.income = String(profile.profile.monthly_income)
  form.essentials = String(profile.profile.monthly_essentials)
  form.goal = profile.profile.goal
}

onMounted(async () => {
  if (!profile.profile) await profile.fetch().catch(() => {})
  fill()
})
watch(() => profile.profile, fill)

async function save() {
  const found: typeof errors.value = {}
  if (!(Number(form.income) > 0)) found.income = t('settings.errIncome')
  if (form.essentials === '' || Number(form.essentials) < 0) found.essentials = t('settings.errEssentials')
  errors.value = found
  if (Object.keys(found).length) return
  busy.value = true
  try {
    await profile.save({ monthly_income: Number(form.income), monthly_essentials: Number(form.essentials), goal: form.goal })
    toast.show(t('settings.saved'))
  } catch (error) {
    toast.show(messageFor(error), 'error')
  } finally {
    busy.value = false
  }
}

function logout() {
  signOut()
  router.push({ name: 'login' })
}
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col items-center overflow-y-auto px-5 py-8">
    <div class="flex w-full max-w-md flex-col gap-5">
      <header class="flex flex-col items-center gap-1 text-center">
        <span class="flex size-14 items-center justify-center rounded-full bg-[#14213d] text-xl font-bold text-[#e8c873]" aria-hidden="true">
          {{ auth.user?.name?.charAt(0).toUpperCase() }}
        </span>
        <h1 class="mt-1 text-xl font-bold text-ink">{{ auth.user?.name }}</h1>
        <p class="text-sm text-ink2" dir="ltr">{{ auth.user?.email }}</p>
      </header>

      <section class="rounded-2xl border border-line bg-card p-4" :aria-label="t('settings.appearance')">
        <h2 class="mb-3 text-sm font-bold text-ink">{{ t('settings.appearance') }}</h2>
        <div class="flex flex-col divide-y divide-line">
          <div class="flex items-center justify-between gap-3 pb-3">
            <span class="text-sm text-ink2">{{ t('theme.label') }}</span>
            <SegmentedControl v-model="ui.theme" :options="themes" :label="t('theme.label')" />
          </div>
          <div class="flex items-center justify-between gap-3 pt-3">
            <span class="text-sm text-ink2">{{ t('lang.label') }}</span>
            <SegmentedControl v-model="ui.locale" :options="languages" :label="t('lang.label')" />
          </div>
        </div>
      </section>

      <section class="rounded-2xl border border-line bg-card p-4" :aria-label="t('settings.profile')">
        <h2 class="mb-3 text-sm font-bold text-ink">{{ t('settings.profile') }}</h2>
        <form novalidate class="flex flex-col gap-3.5" @submit.prevent="save">
          <div class="grid grid-cols-2 gap-3">
            <BaseInput v-model="form.income" type="number" min="0" :label="t('settings.income')" :error="errors.income" />
            <BaseInput v-model="form.essentials" type="number" min="0" :label="t('settings.essentials')" :error="errors.essentials" />
          </div>
          <p class="-mt-2 text-xs text-ink2">{{ t('settings.essentialsHint') }}</p>
          <div class="flex flex-col gap-1.5">
            <span class="text-sm text-ink2">{{ t('goal.label') }}</span>
            <SegmentedControl v-model="form.goal" :options="goals" :label="t('goal.label')" class="w-full [&>button]:flex-1" />
          </div>
          <BaseButton type="submit" variant="primary" block :loading="busy">{{ t('common.save') }}</BaseButton>
        </form>
      </section>

      <button type="button" class="self-center rounded-lg px-3 py-1.5 text-sm text-bad-fg hover:bg-bad-bg" @click="logout">
        {{ t('settings.logout') }}
      </button>
    </div>
  </div>
</template>
