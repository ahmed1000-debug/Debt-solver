import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

import { debtsApi } from '@/api/debts'
import type { Debt, DebtIn, PaymentIn, ScheduleItem } from '@/types/api'

const SCHEDULE_DAYS = 60

export const useDebtsStore = defineStore('debts', () => {
  const debts = ref<Debt[]>([])
  const schedule = ref<ScheduleItem[]>([])
  const loaded = ref(false)

  const active = computed(() => debts.value.filter((debt) => debt.status === 'active'))

  async function fetch(): Promise<void> {
    debts.value = await debtsApi.list()
    loaded.value = true
  }

  async function fetchSchedule(days = SCHEDULE_DAYS): Promise<void> {
    schedule.value = await debtsApi.schedule(days)
  }

  async function add(debt: DebtIn): Promise<Debt> {
    return debtsApi.create(debt)
  }

  async function update(id: number, debt: DebtIn): Promise<Debt> {
    return debtsApi.update(id, debt)
  }

  async function remove(id: number): Promise<void> {
    await debtsApi.remove(id)
  }

  async function pay(id: number, payment: PaymentIn): Promise<Debt> {
    return debtsApi.pay(id, payment)
  }

  function clear(): void {
    debts.value = []
    schedule.value = []
    loaded.value = false
  }

  return { debts, schedule, loaded, active, fetch, fetchSchedule, add, update, remove, pay, clear }
})
