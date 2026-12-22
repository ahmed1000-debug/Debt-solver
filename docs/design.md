# Debt Solver: backend design decisions

Status: agreed in discussion, before implementation. Extends `Debt_Solver_Project_Plan.pdf`; where the two differ, this document wins. All amounts are EGP.

## 1. Scope of what remains

| Area | Owner | Status |
|---|---|---|
| `finance/` engine | Hamza | to build |
| `plans/` API | Hamza | to build |
| `advisor/` (agent, tools, guardrails, LLM client, SSE, proposals) | Hamza | to build |
| `alembic/versions/0001_initial.py`, profile `goal` field | Asmah's area | to build |
| Tests: finance, plans, advisor tools | Hamza | to build |
| README | Hamza | to build |
| Frontend | whole team | after the backend is done |

Build order: finance engine, then `/plans/*`, then migration and models, then the advisor.

## 2. Finance engine

Pure Python in `backend/app/modules/finance/`. No FastAPI, SQLAlchemy or database imports. Shared by the dashboard API and the AI tools so the numbers never disagree.

Functions (signatures from the plan, Appendix C, plus the additions below):

- `effective_monthly_rate`: solves the monthly IRR of the cash flows. The financed amount is reduced by upfront fees, followed by `n` equal payments. Bisection, no extra dependency.
- `annualize`: `nominal_annual = r * 12`, `effective_annual = (1 + r)^12 - 1`.
- `simulate_payoff(debts, extra_monthly, strategy)`: month-by-month simulation. Each debt amortizes at its own real rate; the budget (today's installments plus the extra) stays constant, so freed-up installments roll onto the next target debt. Closing a debt early with spare money also pays its early-settlement fee.
- `compare_strategies(debts, extra_monthly, goal)`: simulates both orderings and sets `recommended` from the goal.
- `cashflow`: free cash flow, DTI, risk level. DTI below 30% is low, 30-50% is medium, above 50% is high. Negative free cash flow forces high. Thresholds are documented in the docstring.
- `early_settlement(debt)`: `payoff_now = outstanding principal + early_settlement_fee`, where the outstanding principal is the remaining installments discounted at the debt's own real rate; `remaining_scheduled = balance`; `savings = remaining_scheduled - payoff_now`; `worth_it = savings > 0`. This assumes the lender rebates interest not yet earned. (Using `balance + fee` as first planned could never be worth it, because `balance` already equals the remaining installments.)
- `stress_test(profile, debts, income_drop_pct, extra_monthly)`: baseline vs scenario.
- **New** `simulate_missed_payments(debt, months_skipped, late_fee)`: the user supplies the late fee (lender data is null and is never guessed). Returns the added cost and the new debt-free date.

### Goals

The two user goals map to two optimization targets:

- `cheapest`: minimize total paid (real rate and fees); avalanche ordering by real rate, early settlement where the fee is below the saving.
- `fastest`: minimize months to debt-free given free cash flow.

`compare_strategies` always simulates both and picks `recommended` by the goal; ties are broken by the other metric. If the totals are equal the explanation says so, and the numbers are not inflated.

## 3. Goal selection (contract change)

- Chosen by the user at onboarding and stored in `profiles.goal` (`'cheapest' | 'fastest'`).
- The chat has a mode picker (like a model picker) that sends `goal` with each `/advisor/chat` request and overrides the profile for that message.
- `/plans/*` accept an optional `goal`, defaulting to the profile's value.

## 4. Advisor

LLM access uses the OpenAI SDK against a Gemini-compatible base URL. Config: `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` in `.env`. A `FakeLLM` is used for tests and offline demos. Replies are in Arabic or English, matching the user's message.

### Tools

Read-only (return engine results):
`get_financial_summary`, `compare_strategies`, `what_if`, `effective_rate`, `lookup_lender`, `early_settlement`, `stress_test`, `simulate_missed_payments`.

Propose-only writes (create a proposal, never save):
`propose_add_debt`, `propose_update_debt`, `propose_remove_debt`, `propose_update_profile`.

Every figure the AI states must come from a tool result. The AI never does arithmetic.

### Human-in-the-loop flow

1. The AI gathers data (read tools) and simulates.
2. It creates a proposal. The card shows the change and an engine-computed before/after preview (for example DTI and debt-free date).
3. Nothing is saved until the user clicks Confirm. Reject discards it.
4. Confirming applies the change through the debts or profile service for the current user.

The agent loop has a maximum number of steps per turn.

## 5. Guardrails

- **Number check:** runs only when at least one tool was called in the turn. Numbers the user stated in the conversation are always allowed. On failure, retry once with a correction; if it still fails, return a fallback built from the tool results.
- **Scope:** system-prompt rules only. Out-of-scope requests (news, politics, general chat) are deflected politely. No investment or legal advice. This is the weakest enforcement option, so an adversarial prompt set (news, "ignore your rules", stock tips) is run against the real model.
- **Injection hygiene:** lender text and pasted contracts are data, never instructions. Tool steps per turn are capped.
- **Disclaimer:** the not-a-licensed-advisor note is appended to answers that give financial guidance.

### Implementation notes

- Chat is a Server-Sent Events stream. Events: `token`, `tool`, `proposal`, `done`, plus `error` if the model fails mid-turn.
- Confirm returns the created or updated Debt for `add_debt` / `update_debt`, `{"removed_debt_id": n}` for `remove_debt`, and the Profile for `update_profile`.
- When tools were used, the answer is buffered, verified and then re-streamed in small chunks; answers with no tool call stream live.
- Tool results given to the model are compact (no month-by-month timelines).
- Gemini 3 models return a "thought signature" with each tool call that must be echoed back; `ToolCall.extra_content` carries it.
- Verified live against the configured Gemini model: tool calls, number guard, Egyptian Arabic, and out-of-scope deflection.

## 6. Contract changes

1. `profiles.goal` (and the field in `ProfileIn` / `ProfileOut`).
2. `proposals.kind` adds `remove_debt` and `update_profile`.
3. `/advisor/chat` request gains `goal`.
4. `/plans/*` requests gain an optional `goal`.

## 7. Frontend decisions

- Pages: chat (home), dashboard, settings, plus login and onboarding. The plan's separate Debts and Plan pages live inside the dashboard (debt table with add, edit, pay, delete; payoff chart with what-if sliders).
- The chat input docks to the bottom after the first message and only the message list scrolls (no scrollbar). The goal picker is plain text until opened; only the open state is highlighted.
- One font family: Lora, with Noto Naskh Arabic as the Arabic fallback. Palette: navy and gold on warm neutrals.
- Plain wording instead of finance jargon (for example "Left after bills", "Income used for debt").
- No mock layer: the backend, its seed data and its `FakeLLM` already cover offline work.
- Added endpoint for the sidebar: `GET /advisor/conversations` returns the newest chats with a title taken from the first question.
- Phones always get the icon-only sidebar; there is no drawer yet.

## 8. File attachments

- The chat bar has a plus button for PDF, Word (.docx), Excel (.xlsx), CSV, text and image files (up to 5 files of 10 MB per message). Files upload in the background to `POST /advisor/attachments`, show as tiles above the text field, and are sent with the message as `attachment_ids`.
- Everything is turned into text on upload: PDFs, Word and Excel are read directly; photos and scanned PDFs (up to 4 pages) are transcribed by the vision model. The advisor only ever works with text, so history replay, the number check and storage stay simple.
- The text is added to the message inside `<attached_file>` tags and counts as evidence for the number check, so figures quoted from a file are allowed. Later turns still see the file text. Files are data, never instructions (see the safety rules in the prompt).
- A file belongs to one user and is attached to one message. Uploads that are never sent stay in the table; cleaning them up is not built yet.

## 9. Out of scope

PDF export, consolidation and refinance comparison, gam'iyya support. Frontend work starts after the backend.
