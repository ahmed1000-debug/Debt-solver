import { api } from '@/api/client'
import type { Debt, DebtIn, Lender, PaymentIn, ScheduleItem } from '@/types/api'

export const debtsApi = {
  list: () => api.get<Debt[]>('/debts'),
  create: (debt: DebtIn) => api.post<Debt>('/debts', debt),
  update: (id: number, debt: DebtIn) => api.put<Debt>(`/debts/${id}`, debt),
  remove: (id: number) => api.delete(`/debts/${id}`),
  pay: (id: number, payment: PaymentIn) => api.post<Debt>(`/debts/${id}/payments`, payment),
  schedule: (days: number) => api.get<ScheduleItem[]>(`/debts/schedule?days=${days}`),
}

export const lendersApi = {
  list: () => api.get<Lender[]>('/lenders'),
}
