---
name: backend-test-gate
description: 'Run backend unit tests after every backend code change. Use for Flask API edits, models/services changes, config updates, and refactors to verify pytest edge-case coverage passes before finishing.'
argument-hint: 'Describe what backend files changed and whether full suite or targeted tests are needed.'
---

# Backend Test Gate

## Outcome
Enforce a repeatable backend quality gate: every backend change is followed by pytest execution, failure triage, minimal fixes, and a final green run.

## When To Use
- Any edits under `backend/app/**`
- Any backend test changes under `backend/tests/**`
- Backend runtime/config changes that can affect behavior or tests (for example `backend/requirements.txt`, `backend/run.py`, app config, extension wiring)
- API, auth, model, database, or external client changes where regressions are possible

## Inputs
- Changed files list (or a short description of backend changes)
- Whether to run targeted tests first or the full backend suite immediately

## Procedure
1. Classify change scope.
- If changed paths include backend files, run this workflow.
- If frontend-only changes, skip this skill.
- If mixed frontend/backend changes, run backend tests for backend-touched files.

2. Decide test command.
- Preferred reliable command from backend folder:
  - `cd /Users/ivanuzunov/Projects/MusicLover/backend && /Users/ivanuzunov/Projects/MusicLover/backend/.venv/bin/python -m pytest -q`
- Equivalent from repo root:
  - `/Users/ivanuzunov/Projects/MusicLover/backend/.venv/bin/python -m pytest -q` (with cwd set to `backend`)

3. Execute tests with deterministic assumptions.
- Keep tests isolated and deterministic.
- Mock external HTTP integrations and avoid live network dependencies.
- Ensure fixture setup/teardown resets DB/session state cleanly.

4. Triage failures by category.
- Environment/config issues (wrong interpreter/venv, missing dependency, invalid app config)
- Fixture/state issues (DB leakage, auth fixture issues, ordering/isolation failures)
- Mock contract issues (wrong patch path, malformed fake response, missing edge-case branch)
- Real behavior regressions in API/service/model logic

5. Apply minimal fixes.
- Prefer test fixes when assertions/mocks are incorrect.
- Fix production code when tests reveal true regressions.
- Keep edits narrowly scoped to the root cause.

6. Re-run tests until stable.
- Re-run full backend suite after each meaningful fix.
- Do not mark work complete until final backend run is fully passing.

7. Optional confidence steps.
- Re-run targeted high-risk modules (auth, artists, service clients) after broad fixes.
- If dependencies changed, verify installability from `backend/requirements.txt`.

## Decision Points
- Targeted vs full suite:
  - Targeted runs are acceptable for quick local diagnosis.
  - Always finish with a full backend suite run.
- Test update vs production code update:
  - Update tests when intended behavior/contracts changed.
  - Update app code when behavior changed unintentionally.
- Warning handling:
  - If tests pass with warnings, report warnings and whether they are pre-existing or newly introduced.

## Completion Criteria
- Backend pytest command exits with code `0`
- No failed tests in the final run
- Any test/config/dependency changes needed for stability are included with the same change
- Results are reported with command used and pass/fail counts

## Reporting Template
- Backend files changed:
- Test command executed:
- Final results: `<N> passed, <M> failed`
- Fixes applied:
- Warnings status:
