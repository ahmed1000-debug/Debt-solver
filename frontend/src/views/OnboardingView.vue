<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'

import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useProfileStore } from '@/stores/profile'
import type { Goal } from '@/types/api'

const { t } = useI18n()
const router = useRouter()
const profile = useProfileStore()
const messageFor = useErrorMessage()

const step = ref(1)
const form = reactive({ income: '', essentials: '', goal: 'cheapest' as Goal })
const errors = ref<{ income?: string; essentials?: string }>({})
const formError = ref('')
const busy = ref(false)
const goals: Goal[] = ['cheapest', 'fastest']

function next() {
  const found: typeof errors.value = {}
  if (!(Number(form.income) > 0)) found.income = t('settings.errIncome')
  if (form.essentials === '' || Number(form.essentials) < 0) found.essentials = t('settings.errEssentials')
  errors.value = found
  if (!Object.keys(found).length) step.value = 2
}

async function finish() {
  busy.value = true
  formError.value = ''
  try {
    await profile.save({
      monthly_income: Number(form.income),
      monthly_essentials: Number(form.essentials),
      goal: form.goal,
    })
    await router.push({ name: 'chat' })
  } catch (error) {
    formError.value = messageFor(error)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="flex flex-col gap-3">
    <div>
      <h2 class="text-lg font-bold text-ink">{{ t('onboarding.title') }}</h2>
      <p class="text-xs text-muted">{{ t('onboarding.step', { n: step }) }}</p>
    </div>

    <form v-if="step === 1" novalidate class="flex flex-col gap-3" @submit.prevent="next">
      <p class="text-sm text-ink2">{{ t('onboarding.incomeTitle') }}</p>
      <BaseInput v-model="form.income" type="number" min="0" :label="t('settings.income')" :error="errors.income" />
      <BaseInput v-model="form.essentials" type="number" min="0" :label="t('settings.essentials')" :hint="t('settings.essentialsHint')" :error="errors.essentials" />
      <BaseButton type="submit" variant="primary" block>{{ t('onboarding.next') }}</BaseButton>
    </form>

    <div v-else class="flex flex-col gap-3">
      <p class="text-sm text-ink2">{{ t('onboarding.goalTitle') }}</p>
      <div role="radiogroup" :aria-label="t('goal.label')" class="flex flex-col gap-2">
        <button
          v-for="goal in goals"
          :key="goal"
          type="button"
          role="radio"
          :aria-checked="form.goal === goal"
          :class="['rounded-xl border px-4 py-3 text-start', form.goal === goal ? 'border-gold bg-gold-soft' : 'border-line hover:bg-hover']"
          @click="form.goal = goal"
        >
          <span class="block text-sm font-bold text-ink">{{ t(`goal.${goal}.title`) }}</span>
          <span class="block text-[13px] text-ink2">{{ t(`goal.${goal}.sub`) }}</span>
        </button>
      </div>
      <p v-if="formError" class="text-sm text-bad-fg" role="alert">{{ formError }}</p>
      <div class="flex gap-2">
        <BaseButton @click="step = 1">{{ t('onboarding.back') }}</BaseButton>
        <BaseButton variant="primary" class="flex-1" :loading="busy" @click="finish">{{ t('onboarding.finish') }}</BaseButton>
      </div>
    </div>
  </div>
</template>
