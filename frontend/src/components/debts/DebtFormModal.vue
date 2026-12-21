<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'

import { lendersApi } from '@/api/debts'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseSelect from '@/components/ui/BaseSelect.vue'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useDebtsStore } from '@/stores/debts'
import type { Debt, DebtIn, DebtType, Lender } from '@/types/api'
import { addDaysIso } from '@/utils/dates'

const props = defineProps<{ open: boolean; debt: Debt | null }>()
const emit = defineEmits<{ close: []; saved: [name: string, edited: boolean] }>()

const { t } = useI18n()
const debts = useDebtsStore()
const messageFor = useErrorMessage()

interface Form {
  lender: string; type: DebtType; name: string; original: string; monthly: string
  totalMonths: string; monthsLeft: string; balance: string; fees: string; early: string; nextDue: string
}

const DEFAULT_DUE_IN_DAYS = 30
const blank = (): Form => ({
  lender: '', type: 'bnpl', name: '', original: '', monthly: '', totalMonths: '', monthsLeft: '',
  balance: '', fees: '0', early: '0', nextDue: addDaysIso(DEFAULT_DUE_IN_DAYS),
})
const fromDebt = (d: Debt): Form => ({
  lender: d.lender, type: d.type, name: d.name, original: String(d.original_amount),
  monthly: String(d.monthly_payment), totalMonths: String(d.total_months),
  monthsLeft: String(d.months_left), balance: String(d.balance), fees: String(d.fees_total),
  early: String(d.early_settlement_fee), nextDue: d.next_due_date,
})

const form = reactive<Form>(blank())
const errors = ref<Partial<Record<keyof Form, string>>>({})
const formError = ref('')
const saving = ref(false)
const lenders = ref<Lender[]>([])
const balanceEdited = ref(false)

const typeOptions = (['bnpl', 'card', 'loan', 'store'] as DebtType[]).map((value) => ({
  value, label: t(`debt.types.${value}`),
}))

watch(
  () => props.open,
  async (open) => {
    if (!open) return
    Object.assign(form, props.debt ? fromDebt(props.debt) : blank())
    balanceEdited.value = props.debt !== null
    errors.value = {}
    formError.value = ''
    if (!lenders.value.length) lenders.value = await lendersApi.list().catch(() => [])
  },
)

/** The amount left to pay follows monthly payment x months left until the user types their own. */
watch(
  () => [form.monthly, form.monthsLeft],
  () => {
    if (balanceEdited.value) return
    const total = Number(form.monthly) * Number(form.monthsLeft)
    form.balance = total > 0 ? String(Math.round(total * 100) / 100) : ''
  },
)

function validate(): boolean {
  const n = (value: string) => Number(value)
  const found: Partial<Record<keyof Form, string>> = {}
  if (!form.lender.trim()) found.lender = t('debt.errLender')
  if (!form.name.trim()) found.name = t('debt.errName')
  if (!(n(form.original) > 0)) found.original = t('debt.errPositive')
  if (!(n(form.monthly) > 0)) found.monthly = t('debt.errPositive')
  if (!Number.isInteger(n(form.totalMonths)) || n(form.totalMonths) < 1) found.totalMonths = t('debt.errMonths')
  if (!Number.isInteger(n(form.monthsLeft)) || n(form.monthsLeft) < 1) found.monthsLeft = t('debt.errMonths')
  else if (n(form.monthsLeft) > n(form.totalMonths)) found.monthsLeft = t('debt.errLeft')
  if (!(n(form.balance) > 0)) found.balance = t('debt.errPositive')
  if (n(form.fees) < 0 || form.fees === '') found.fees = t('debt.errNegative')
  else if (n(form.original) > 0 && n(form.fees) >= n(form.original)) found.fees = t('debt.errFees')
  if (n(form.early) < 0 || form.early === '') found.early = t('debt.errNegative')
  if (!form.nextDue) found.nextDue = t('debt.errDate')
  errors.value = found
  return Object.keys(found).length === 0
}

function toDebtIn(): DebtIn {
  const round = (value: string) => Math.round(Number(value) * 100) / 100
  return {
    name: form.name.trim(), lender: form.lender.trim(), type: form.type,
    original_amount: round(form.original), balance: round(form.balance),
    monthly_payment: round(form.monthly), total_months: Number(form.totalMonths),
    months_left: Number(form.monthsLeft), fees_total: round(form.fees),
    early_settlement_fee: round(form.early), next_due_date: form.nextDue,
  }
}

async function submit() {
  if (!validate()) return
  saving.value = true
  formError.value = ''
  try {
    const data = toDebtIn()
    if (props.debt) await debts.update(props.debt.id, data)
    else await debts.add(data)
    emit('saved', data.name, props.debt !== null)
  } catch (error) {
    formError.value = messageFor(error)
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <BaseModal :open="open" :title="debt ? t('debt.editTitle') : t('debt.addTitle')" @close="emit('close')">
    <form novalidate class="grid grid-cols-2 gap-2.5" @submit.prevent="submit">
      <BaseInput v-model="form.lender" :label="t('debt.lender')" list="lender-names" :error="errors.lender" />
      <datalist id="lender-names"><option v-for="lender in lenders" :key="lender.id" :value="lender.name" /></datalist>
      <BaseSelect v-model="form.type" :label="t('debt.type')" :options="typeOptions" />
      <BaseInput v-model="form.name" class="col-span-2" :label="t('debt.name')" :placeholder="t('debt.namePlaceholder')" :error="errors.name" />
      <BaseInput v-model="form.original" type="number" min="0" :label="t('debt.original')" :error="errors.original" />
      <BaseInput v-model="form.monthly" type="number" min="0" :label="t('debt.monthly')" :error="errors.monthly" />
      <BaseInput v-model="form.totalMonths" type="number" min="1" :label="t('debt.totalMonths')" :error="errors.totalMonths" />
      <BaseInput v-model="form.monthsLeft" type="number" min="1" :label="t('debt.monthsLeft')" :error="errors.monthsLeft" />
      <BaseInput :model-value="form.balance" type="number" min="0" :label="t('debt.leftToPay')" :error="errors.balance" @update:model-value="form.balance = $event; balanceEdited = true" />
      <BaseInput v-model="form.fees" type="number" min="0" :label="t('debt.fees')" :error="errors.fees" />
      <BaseInput v-model="form.early" type="number" min="0" :label="t('debt.earlyFee')" :error="errors.early" />
      <BaseInput v-model="form.nextDue" type="date" :label="t('debt.nextDue')" :error="errors.nextDue" />
      <p v-if="formError" class="col-span-2 text-xs text-bad-fg" role="alert">{{ formError }}</p>
      <div class="col-span-2 mt-1 flex justify-end gap-2">
        <BaseButton @click="emit('close')">{{ t('common.cancel') }}</BaseButton>
        <BaseButton type="submit" variant="primary" :loading="saving">{{ debt ? t('common.save') : t('debt.addTitle') }}</BaseButton>
      </div>
    </form>
  </BaseModal>
</template>
