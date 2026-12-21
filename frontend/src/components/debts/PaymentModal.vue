<script setup lang="ts">
import { ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'

import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useDebtsStore } from '@/stores/debts'
import type { Debt } from '@/types/api'
import { todayIso } from '@/utils/dates'

const props = defineProps<{ open: boolean; debt: Debt | null }>()
const emit = defineEmits<{ close: []; saved: [] }>()

const { t } = useI18n()
const debts = useDebtsStore()
const messageFor = useErrorMessage()

const amount = ref('')
const paidOn = ref(todayIso())
const error = ref('')
const saving = ref(false)

/** Starts with this month's installment filled in. */
watch(
  () => props.open,
  (open) => {
    if (!open || !props.debt) return
    amount.value = String(Math.min(props.debt.monthly_payment, props.debt.balance))
    paidOn.value = todayIso()
    error.value = ''
  },
)

async function submit() {
  const debt = props.debt
  const value = Math.round(Number(amount.value) * 100) / 100
  if (!debt) return
  if (!(value > 0)) return (error.value = t('debt.errPositive'))
  if (value > debt.balance) return (error.value = t('debt.payTooMuch'))
  saving.value = true
  try {
    await debts.pay(debt.id, { amount: value, paid_on: paidOn.value })
    emit('saved')
  } catch (e) {
    error.value = messageFor(e)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <BaseModal :open="open" :title="`${t('debt.payTitle')}${debt ? ` · ${debt.name}` : ''}`" @close="emit('close')">
    <form novalidate class="flex flex-col gap-2.5" @submit.prevent="submit">
      <BaseInput v-model="amount" type="number" min="0" :label="t('debt.payAmount')" :error="error" />
      <BaseInput v-model="paidOn" type="date" :label="t('debt.payDate')" />
      <div class="mt-1 flex justify-end gap-2">
        <BaseButton @click="emit('close')">{{ t('common.cancel') }}</BaseButton>
        <BaseButton type="submit" variant="primary" :loading="saving">{{ t('dashboard.pay') }}</BaseButton>
      </div>
    </form>
  </BaseModal>
</template>
