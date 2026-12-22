# Debt Solver

AI-assisted installment-debt advisor for people in Egypt. A dashboard backend plus an AI
advisor that both read the same data and use the same finance engine, so the numbers on
screen and the numbers in chat cannot disagree. All amounts are EGP.

See [docs/design.md](docs/design.md) for the design decisions and
[docs/lenders_sources.md](docs/lenders_sources.md) for where lender data comes from.

## Run

```bash
cp .env.example .env     # then set LLM_API_KEY and LLM_MODEL
docker compose up        # postgres + backend (http://localhost:8000/docs)
```

Without Docker:

```bash
cd backend
uv venv && uv pip install -e ".[dev]"
.venv/bin/pytest                     # all tests, no network, no API key
.venv/bin/alembic upgrade head       # create tables (dev also auto-creates them)
```

### Frontend

```bash
cd frontend
cp .env.example .env     # VITE_API_URL, default http://localhost:8000
npm install
npm run dev              # http://localhost:5173
npm test                 # unit tests (vitest)
npm run build            # type-check + production build
```

Vue 3, Vite, TypeScript, Pinia, Vue Router, vue-i18n (Arabic default, English), Tailwind 4 and
ECharts. `docker compose up` also starts it. Log in with the demo account
(`demo@debtsolver.dev` / `demo1234`, created by the seed command) or register.

## Environment

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `JWT_SECRET`, `AUTH_DISABLED` | Login. `AUTH_DISABLED=true` acts as the demo user (id 1) |
| `LLM_API_KEY`, `LLM_MODEL` | Advisor model |
| `LLM_BASE_URL` | Any OpenAI-compatible endpoint (default: Gemini) |

## How the backend fits together

```
router -> service -> (finance engine | other module's service) -> database
```

One folder per feature under `backend/app/modules/`; a module never imports another
module's models, only its `service.py`. `main.py` discovers every `router.py` and
`db.py` every `models.py`, so adding a module needs no edits to shared files.

| Module | Responsibility |
|---|---|
| `auth`, `profile` | Accounts, income, essentials, goal (`cheapest` / `fastest`) |
| `debts`, `lenders` | Debts, payments, schedule; sourced lender reference data |
| `finance` | Pure engine, no DB or web imports: real rates, payoff simulation, cash flow, early settlement, stress and missed-payment scenarios |
| `plans` | `/plans/*` endpoints: load the user's data, call the engine, shape the answer |
| `advisor` | Chat (SSE), tools, guardrails, and human-confirmed proposals |

### Advisor in one picture

```
user message -> AdvisorAgent loop -> LLMClient (OpenAI SDK, Gemini by default)
                    |  tool calls
                    v
        read tools (engine results)      propose_* tools -> Proposal (pending)
                    |                                            |
        NumberGuard checks the answer                  user clicks Confirm
        (retry once, then safe fallback)               -> debts/profile service
```

- The model never does arithmetic: every figure comes from a tool result.
- It can only *propose* changes. Nothing is saved until the user confirms the card.
- Scope is enforced by the system prompt; out-of-scope questions are deflected.

## Endpoints

`/auth/*`, `/profile`, `/debts`, `/lenders`, `/plans/{summary,strategies,what-if,early-settlement}`,
`/advisor/{chat,attachments,conversations,conversations/{id},proposals/{id}/confirm|reject}`, `/health`.
Errors use one shape: `{"error": {"code", "message"}}`.

## Frontend structure

```
frontend/src/
  api/          one small module per backend area + the fetch/SSE client
  stores/       Pinia: auth, profile, debts, plan, advisor (chat), ui (theme, language)
  composables/  formatting, toasts, dashboard data, click-outside, media query
  components/   ui (kit), layout (sidebar, top bar), advisor (chat), dashboard, debts
  views/        Chat, Dashboard, Settings, Login, Onboarding
  i18n/         ar.json, en.json
  styles/       tokens.css (all colors, light and dark), base.css
```

Rules: components never call `fetch` (stores and `api/` do); every color comes from
`tokens.css`; every string comes from `i18n/`; layout uses logical properties so Arabic
(right-to-left) works without separate styles.
