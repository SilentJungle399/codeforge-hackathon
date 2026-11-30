# Morrow onboarding frontend

Next.js customer onboarding prototype for the health insurance assistant. It renders form configuration returned by FastAPI and keeps assistant threads separate by stable field ID.

## Setup and run

```bash
npm install
copy .env.example .env.local
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The root route redirects to `/login`; successful sign-in opens `/onboarding`.

The app uses FastAPI by default at `http://localhost:8000`. Apply the API database migrations and start the backend; it reads form, product, and knowledge data directly from the repository's `company-data/` JSON files. PostgreSQL remains in use for account and application state. Then start the frontend. Set `NEXT_PUBLIC_API_BASE_URL` if the API runs at another origin. Mocks are available only as an explicit standalone UI demo:

```dotenv
NEXT_PUBLIC_USE_MOCKS=true
```

The app calls the `/api/v1` routes and payloads documented in [`../contracts/http-api.md`](../contracts/http-api.md). Successful auth tokens and per-account application IDs are retained in browser local storage for this prototype. The frontend never sends field labels, product facts, or knowledge as trusted assistant context.

## Commands

```bash
npm run dev
npm run build
npm run lint
npm test
```

## Mock demonstration

- Sign in or create an account (the mock accepts any valid form entry).
- Navigate the configured stages and edit fields.
- Open help for any of the nine configured help topics.
- Ask a question, see incremental response chunks, then ask a follow-up.
- Switch fields to see independent histories; close and reopen help without losing form answers.
- Ask “What if information isn’t available?” to see the needs-human message and placeholder button.

## Known integration limits

- Authentication uses a bearer access token in local storage as a provisional adapter; the backend session mechanism remains a team decision.
- The mock fixture illustrates the shape and interaction only. Product wording/options must come from the backend company-data form pack in integrated mode.
- The human-assistance control is intentionally a non-functional placeholder.
