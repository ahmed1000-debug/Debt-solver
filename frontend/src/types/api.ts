/** Shapes of the Debt Solver backend (see the backend schemas). Money is EGP. */

export type Locale = 'ar' | 'en'
export type Goal = 'cheapest' | 'fastest'
export type RiskLevel = 'low' | 'medium' | 'high'
export type Strategy = 'avalanche' | 'snowball'
export type DebtType = 'bnpl' | 'card' | 'loan' | 'store'

export interface User {
  id: number
  email: string
  name: string
  language: Locale
}

export interface TokenOut {
  access_token: string
  user: User
}

export interface Profile {
  monthly_income: number
  monthly_essentials: number
  currency: string
  goal: Goal
  onboarding_done: boolean
}

export type ProfileIn = Pick<Profile, 'monthly_income' | 'monthly_essentials' | 'goal'> & {
  onboarding_done?: boolean
}

export interface DebtIn {
  name: string
  lender: string
  type: DebtType
  original_amount: number
  balance: number
  monthly_payment: number
  total_months: number
  months_left: number
  fees_total: number
  early_settlement_fee: number
  next_due_date: string
}

export interface Debt extends DebtIn {
  id: number
  user_id: number
  status: 'active' | 'paid'
}

export interface PaymentIn {
  amount: number
  paid_on: string
}

export interface ScheduleItem {
  debt_id: number
  debt_name: string
  due_date: string
  amount: number
  overdue: boolean
}

export interface Lender {
  id: string
  name: string
  type: string
  admin_fee_pct: number | null
  markup_range: number[] | null
  early_settlement_rule: string | null
  source_url: string
  last_checked: string
}

export interface DebtCost {
  debt_id: number
  effective_monthly_rate: number
  effective_annual_rate: number
  total_cost: number
  hidden_cost: number
}

export interface Summary {
  total_debt: number
  monthly_obligations: number
  free_cash_flow: number
  dti: number
  risk_level: RiskLevel
  per_debt: DebtCost[]
}

export interface TimelinePoint {
  month: number
  total_balance: number
  per_debt: Record<string, number>
}

export interface PayoffResult {
  strategy: Strategy
  months_to_debt_free: number
  debt_free_date: string
  total_paid: number
  total_interest: number
  order: number[]
  timeline: TimelinePoint[]
}

export interface Strategies {
  avalanche: PayoffResult
  snowball: PayoffResult
  recommended: Strategy
}

export interface WhatIf {
  baseline: PayoffResult
  scenario: PayoffResult
  delta_months: number
  delta_cost: number
  monthly_shortfall: number
  affordable: boolean
}

export interface EarlySettlement {
  payoff_now: number
  remaining_scheduled: number
  savings: number
  worth_it: boolean
}

export interface ConversationSummary {
  id: number
  title: string
  created_at: string
}

export type AttachmentKind = 'pdf' | 'word' | 'excel' | 'image' | 'text'

export interface AttachmentRef {
  id: number
  filename: string
  kind: AttachmentKind
}

export interface StoredMessage {
  role: 'user' | 'assistant'
  content: string
  created_at: string
  attachments?: AttachmentRef[]
}

export type ProposalKind = 'add_debt' | 'update_debt' | 'remove_debt' | 'update_profile'

export interface ImpactSnapshot {
  monthly_obligations: number
  free_cash_flow: number
  dti: number
  risk_level: RiskLevel
  months_to_debt_free: number | null
  total_paid: number | null
}

export interface Proposal {
  id: number
  kind: ProposalKind
  payload: { debt_id?: number; data: Record<string, unknown> }
  summary: { before: ImpactSnapshot; after: ImpactSnapshot } | null
}

/** Events the chat stream sends. */
export type ChatEvent =
  | { event: 'token'; data: { text: string } }
  | { event: 'tool'; data: { name: string } }
  | { event: 'proposal'; data: Proposal }
  | { event: 'error'; data: { code: string; message: string } }
  | { event: 'done'; data: { conversation_id: number; title?: string | null } }

export interface ChatRequest {
  conversation_id?: number
  message: string
  attachment_ids?: number[]
  language?: Locale
  goal?: Goal
}
