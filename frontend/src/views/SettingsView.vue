<script setup lang="ts">
import { onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/ui/BaseButton.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import SegmentedControl from '@/components/ui/SegmentedControl.vue'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useSession } from '@/composables/useSession'
import { useToast } from '@/composables/useToast'
import { useProfileStore } from '@/stores/profile'
import { useUiStore } from '@/stores/ui'
import type { Goal, Locale } from '@/types/api'
import type { Theme } from '@/stores/ui'

const { t } = useI18n()
const router = useRouter()
const ui = useUiStore()
const profile = useProfileStore()
const toast = useToast()
const messageFor = useErrorMessage()
const { signOut } = useSession()

const form = reactive({ income: '', essentials: '', goal: 'cheapest' as Goal })
const errors = ref<{ income?: string; essentials?: string }>({})
const busy = ref(false)

const themes: { value: Theme; label: string }[] = [
  { value: 'light', label: t('theme.light') },
  { value: 'dark', label: t('theme.dark') },
]
const languages: { value: Locale; label: string }[] = [
  { value: 'ar', label: 'العربية' },
  { value: 'en', label: 'English' },
]
const goals = (['cheapest', 'fastest'] as Goal[]).map((value) => ({ value, label: t(`goal.${value}.title`) }))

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
  <div class="flex min-h-0 flex-1 flex-col gap-3 overflow-y-auto px-5 pb-6 pt-2">
    <h1 class="text-xl font-bold text-ink">{{ t('settings.title') }}</h1>
    <div class="flex max-w-xl flex-col gap-3">
      <BaseCard :title="t('settings.appearance')">
        <div class="flex items-center justify-between gap-3 py-1.5">
          <span class="text-sm text-ink2">{{ t('theme.label') }}</span>
          <SegmentedControl v-model="ui.theme" :options="themes" :label="t('theme.label')" />
        </div>
        <div class="flex items-center justify-between gap-3 py-1.5">
          <span class="text-sm text-ink2">{{ t('lang.label') }}</span>
          <SegmentedControl v-model="ui.locale" :options="languages" :label="t('lang.label')" />
        </div>
      </BaseCard>

      <BaseCard :title="t('settings.profile')">
        <form novalidate class="flex flex-col gap-3" @submit.prevent="save">
          <BaseInput v-model="form.income" type="number" min="0" :label="t('settings.income')" :error="errors.income" />
          <BaseInput v-model="form.essentials" type="number" min="0" :label="t('settings.essentials')" :hint="t('settings.essentialsHint')" :error="errors.essentials" />
          <div class="flex items-center justify-between gap-3">
            <span class="text-sm text-ink2">{{ t('goal.label') }}</span>
            <SegmentedControl v-model="form.goal" :options="goals" :label="t('goal.label')" />
          </div>
          <div class="flex justify-end"><BaseButton type="submit" variant="primary" :loading="busy">{{ t('common.save') }}</BaseButton></div>
        </form>
      </BaseCard>

      <div><BaseButton variant="danger" @click="logout">{{ t('settings.logout') }}</BaseButton></div>
    </div>
  </div>
</template>
