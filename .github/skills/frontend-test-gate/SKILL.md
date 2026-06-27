---
name: frontend-test-gate
description: 'Run frontend unit tests after every frontend code change. Use for React/TypeScript edits, refactors, bug fixes, styling updates, and service/context changes to verify mocked-data tests pass before finishing.'
argument-hint: 'Describe what frontend files changed and whether full suite or targeted tests are needed.'
---

# Frontend Test Gate

## Outcome
Enforce a repeatable quality gate: every frontend change must be followed by test execution, failure triage, fixes, and a final passing run.

## When To Use
- Any edits under `frontend/src/**`
- Any frontend config changes that can affect runtime or testing (for example `frontend/package.json`, `frontend/vitest.config.ts`, `frontend/vite.config.ts`)
- Any UI/service/auth/routing changes where regressions are possible

## Inputs
- Changed files list (or a description of what changed)
- Whether to run a targeted subset first or the full suite immediately

## Procedure
1. Classify change scope.
- If changed paths include only frontend files, proceed with this workflow.
- If backend-only changes, skip this skill.
- If mixed frontend/backend changes, still run frontend tests for frontend-touched files.

2. Decide test command.
- Preferred reliable command from repo root:
  - `npm --prefix /Users/ivanuzunov/Projects/MusicLover/frontend run test`
- If currently inside `frontend/`, equivalent command:
  - `npm run test`
- If no frontend code changed and user asks for a quick check, optionally run build-only check:
  - `npm --prefix /Users/ivanuzunov/Projects/MusicLover/frontend run build`

3. Execute tests with mocked data assumptions.
- Ensure tests do not depend on a running backend service.
- Use mocks/stubs for APIs, auth state, storage, and routing as needed.

4. Triage failures by category.
- Environment/config issues (for example wrong Vitest environment, missing setup file, wrong working directory)
- Test isolation issues (missing cleanup, shared state leakage between tests)
- Incorrect mocks (bad request shape, wrong endpoint expectation, missing stub)
- Real behavior regressions introduced by code changes

5. Apply minimal fixes.
- Prefer fixing tests when expectations are wrong.
- Fix app code when tests expose real regressions.
- Keep changes scoped to the root cause; avoid unrelated refactors.

6. Re-run tests until stable.
- Re-run full frontend test suite after each meaningful fix.
- Do not mark task complete until all frontend tests pass in one final run.

7. Optional confidence step.
- Run production build after test fixes:
  - `npm --prefix /Users/ivanuzunov/Projects/MusicLover/frontend run build`

## Decision Points
- Targeted vs full suite:
  - Start targeted only for very small localized changes.
  - Always end with full frontend suite.
- Fail-fast vs continue:
  - Fix infrastructure/config failures first; app-level failures later.
- Test update vs production code update:
  - If behavior contract changed intentionally, update test expectations.
  - If behavior changed unintentionally, restore behavior in app code.

## Completion Criteria
- Frontend test command exits with code `0`
- No failed tests in the final run
- Any config/setup changes required by tests are committed with the same change
- If run, frontend build also exits with code `0`

## Reporting Template
- Frontend files changed:
- Test command executed:
- Final results: `<N> passed, <M> failed`
- Fixes applied:
- Build check status (optional):
