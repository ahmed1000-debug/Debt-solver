<script setup lang="ts">
import { IconPlus, IconSparkles } from '@tabler/icons-vue'
import { computed, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'

import DueSoonList from '@/components/dashboard/DueSoonList.vue'
import IncomeRing from '@/components/dashboard/IncomeRing.vue'
import KpiCard from '@/components/dashboard/KpiCard.vue'
import PayoffChart from '@/components/dashboard/PayoffChart.vue'
import PayoffControls from '@/components/dashboard/PayoffControls.vue'
import StrategyBars from '@/components/dashboard/StrategyBars.vue'
import TrueCostList from '@/components/dashboard/TrueCostList.vue'
import ConfirmDialog from '@/components/debts/ConfirmDialog.vue'
import DebtFormModal from '@/components/debts/DebtFormModal.vue'
import DebtTable from '@/components/debts/DebtTable.vue'
import PaymentModal from '@/components/debts/PaymentModal.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BaseEmptyState from '@/components/ui/BaseEmptyState.vue'
import BaseSkeleton from '@/components/ui/BaseSkeleton.vue'
import { useDashboard } from '@/composables/useDashboard'
import { useErrorMessage } from '@/composables/useErrorMessage'
import { useFormat } from '@/composables/useFormat'
import { useToast } from '@/composables/useToast'
import { useDebtsStore } from '@/stores/debts'
import { usePlanStore } from '@/stores/plan'
import type { Debt } from '@/types/api'

const { t } = useI18n()
const { money, monthYear } = useFormat()
const toast = useToast()
const messageFor = useErrorMessage()
const debts = useDebtsStore()
const plan = usePlanStore()
const dash = useDashboard()

const formOpen = ref(false)
const editing = ref<Debt | null>(null)
const paying = ref<Debt | null>(null)
const deleting = ref<Debt | null>(null)
const deletingBusy = ref(false)

const firstLoad = computed(() => dash.loading.value && !debts.loaded)
const isEmpty = computed(() => debts.loaded && debts.active.length === 0)
const summary = computed(() => plan.summary)

onMounted(dash.load)

function openAdd() {
  editing.value = null
  formOpen.value = true
}
function openEdit(debt: Debt) {
  editing.value = debt
  formOpen.value = true
}
function payById(debtId: number) {
  paying.value = debts.debts.find((debt) => debt.id === debtId) ?? null
}

async function onSaved(name: string, edited: boolean) {
  formOpen.value = false
  await dash.load()
  toast.show(t(edited ? 'debt.updated' : 'debt.added', { name }))
}
async function onPaid() {
  paying.value = null
  await dash.load()
  toast.show(t('debt.paid'))
}
async function confirmDelete() {
  if (!deleting.value) return
  deletingBusy.value = true
  try {
    await debts.remove(deleting.value.id)
    deleting.value = null
    await dash.load()
    toast.show(t('debt.deleted'))
  } catch (error) {
    toast.show(messageFor(error), 'error')
  } finally {
    deletingBusy.value = false
  }
}
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col gap-2.5 overflow-y-auto px-3.5 pb-4 pt-2">
    <header class="flex flex-wrap items-center justify-between gap-2">
      <h1 class="text-xl font-bold text-ink">{{ t('dashboard.title') }}</h1>
      <div class="flex gap-2">
        <RouterLink :to="{ name: 'chat' }" class="inline-flex items-center gap-1.5 rounded-full bg-active px-4 py-2 text-[13px] font-bold text-ink hover:bg-line">
          <IconSparkles :size="16" />{{ t('dashboard.askAi') }}
        </RouterLink>
        <BaseButton variant="primary" @click="openAdd"><IconPlus :size="16" />{{ t('dashboard.addDebt') }}</BaseButton>
      </div>
    </header>

    <div v-if="dash.error.value" class="flex items-center justify-between gap-3 rounded-2xl bg-bad-bg px-4 py-3 text-sm text-bad-fg" role="alert">
      {{ t('dashboard.loadFailed') }}: {{ dash.error.value }}
      <BaseButton @click="dash.load">{{ t('common.retry') }}</BaseButton>
    </div>

    <div v-if="firstLoad" class="grid grid-cols-12 gap-2.5" aria-busy="true">
      <BaseSkeleton v-for="n in 4" :key="n" class="col-span-6 h-20 lg:col-span-3" />
      <BaseSkeleton class="col-span-12 h-64 lg:col-span-8" />
      <BaseSkeleton class="col-span-12 h-64 lg:col-span-4" />
    </div>

    <BaseCard v-else-if="isEmpty">
      <BaseEmptyState :title="t('dashboard.emptyTitle')" :body="t('dashboard.emptyBody')">
        <BaseButton variant="primary" @click="openAdd"><IconPlus :size="16" />{{ t('dashboard.addDebt') }}</BaseButton>
      </BaseEmptyState>
    </BaseCard>

    <div v-else-if="summary" class="grid grid-cols-12 gap-2.5">
      <KpiCard class="col-span-6 lg:col-span-3" :label="t('dashboard.owe')" :value="money(summary.total_debt)" :sub="t('dashboard.debtsCount', { n: debts.active.length })" />
      <KpiCard class="col-span-6 lg:col-span-3" :label="t('dashboard.payMonthly')" :value="money(summary.monthly_obligations)" />
      <KpiCard class="col-span-6 lg:col-span-3" :label="t('dashboard.leftAfterBills')" :value="money(summary.free_cash_flow)" />
      <KpiCard
        class="col-span-6 lg:col-span-3"
        :label="t('dashboard.debtFreeBy')"
        :value="dash.best.value ? monthYear(dash.best.value.debt_free_date) : '—'"
        :sub="dash.best.value ? t('dashboard.inMonths', { n: dash.best.value.months_to_debt_free }) : undefined"
      />

      <div class="col-span-12 grid grid-rows-2 gap-2.5 lg:col-span-8">
        <BaseCard class="h-full" :title="t('dashboard.balanceOverTime')">
          <template #action>
            <span class="flex gap-3 text-xs text-ink2">
              <span class="flex items-center gap-1"><i class="size-2 rounded-full bg-navy" />{{ t('dashboard.order.avalanche') }}</span>
              <span class="flex items-center gap-1"><i class="size-2 rounded-full bg-gold" />{{ t('dashboard.order.snowball') }}</span>
            </span>
          </template>
          <PayoffChart v-if="plan.strategies" :avalanche="plan.strategies.avalanche" :snowball="plan.strategies.snowball" />
          <BaseSkeleton v-else class="h-[190px]" />
          <PayoffControls v-model:extra="dash.extra.value" v-model:income-drop="dash.incomeDrop.value" :what-if="plan.whatIf" />
        </BaseCard>

        <BaseCard class="h-full" :title="t('dashboard.trueCost')">
          <TrueCostList :debts="debts.active" :costs="summary.per_debt" />
        </BaseCard>
      </div>
      <div class="col-span-12 grid grid-rows-2 gap-2.5 lg:col-span-4">
        <BaseCard class="h-full" :title="t('dashboard.incomeUsed')">
          <div class="flex flex-1 items-center justify-center"><IncomeRing :dti="summary.dti" :risk="summary.risk_level" /></div>
          <h3 class="mb-2 mt-4 text-sm font-bold text-ink">{{ t('dashboard.payOrder') }}</h3>
          <StrategyBars v-if="plan.strategies" :avalanche="plan.strategies.avalanche" :snowball="plan.strategies.snowball" :recommended="plan.strategies.recommended" />
        </BaseCard>

        <BaseCard class="h-full" :title="t('dashboard.dueSoon')">
          <DueSoonList :items="debts.schedule" @pay="payById" />
        </BaseCard>

      </div>

      <BaseCard class="col-span-12" :title="t('dashboard.yourDebts')">
        <DebtTable :debts="debts.active" :settlements="plan.settlements" @pay="paying = $event" @edit="openEdit" @remove="deleting = $event" />
      </BaseCard>
    </div>

    <DebtFormModal :open="formOpen" :debt="editing" @close="formOpen = false" @saved="onSaved" />
    <PaymentModal :open="paying !== null" :debt="paying" @close="paying = null" @saved="onPaid" />
    <ConfirmDialog
      :open="deleting !== null"
      :title="t('debt.deleteTitle')"
      :body="t('debt.deleteBody', { name: deleting?.name ?? '' })"
      :confirm-label="t('common.delete')"
      :loading="deletingBusy"
      @confirm="confirmDelete"
      @close="deleting = null"
    />
  </div>
</template>
