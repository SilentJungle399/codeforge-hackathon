# Morrow onboarding frontend

Next.js customer onboarding prototype for the health insurance assistant. It renders form configuration returned by FastAPI and keeps assistant threads separate by stable field ID.

## Setup and run

```bash
npm install
copy .env.example .env.local
npm run dev
```

Open [http://localhost:3000](http://localhost:3000). The root route redirects to `/login`; successful sign-in opens `/onboarding`.

With no `NEXT_PUBLIC_API_BASE_URL`, the app starts in standalone mock mode. Its form fixture and assistant replies are synthetic UI examples, marked in the interface as demo data. To use FastAPI, set the public origin, for example:

```dotenv
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_USE_MOCKS=false
```

The app calls the `/api/v1` routes from `docs/PROJECT-SPEC.md` Sections 7.2–7.3. The backend's exact auth and application payload schemas are still unpublished; those adapter payloads currently use `{email, password}`, registration `{full_name, email, password}`, and application `{product_type: "health_insurance"}`. Update `components/OnboardingExperience.tsx` when FastAPI publishes exact examples/OpenAPI. The frontend never sends field labels, product facts, or knowledge as trusted assistant context.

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

- HTTP auth and application request/response details remain unresolved in the shared spec. The adapter is isolated in `app/page.tsx` and `lib/contracts.ts` for the backend contract update.
- Authentication uses a bearer access token in local storage as a provisional adapter; the backend session mechanism remains a team decision.
- The mock fixture illustrates the shape and interaction only. Product wording/options must come from the backend company-data form pack in integrated mode.
- The human-assistance control is intentionally a non-functional placeholder.
