---
name: python-format-gate
description: 'Apply Python industry-standard formatting and import ordering after Python code changes. Use for Flask API, models, services, tests, and refactors to keep style consistent and avoid lint noise.'
argument-hint: 'Describe which Python files changed and whether to run formatters on changed files or the full backend tree.'
---

# Python Format Gate

## Outcome
Apply repeatable Python formatting best practices after code edits so style stays consistent, imports are ordered, and code is ready for review.

## When To Use
- Any edits to Python files under `backend/**/*.py`
- New Python files added in backend app/tests
- Refactors that can alter whitespace, line wraps, or imports
- Before opening a PR or after finishing backend implementation work

## Inputs
- Changed Python files list (or a short description of what changed)
- Scope choice: changed files only or full backend tree
- Strictness choice: format only, or format plus autofix lint

## Procedure
1. Classify scope.
- If only a few files changed, start with changed-files mode for speed.
- If broad refactor or many files changed, use full-backend mode.

2. Detect formatter stack.
- Prefer Ruff-first workflow if `ruff` is available.
- Otherwise use Black + isort.
- If none are available, install in active backend environment:
  - `ruff` (preferred single-tool stack), or
  - `black` and `isort`.

3. Run formatting.
- Ruff-first (preferred):
  - `ruff format <targets>`
  - Optional strict pass: `ruff check --fix <targets>`
- Black + isort fallback:
  - `isort <targets>`
  - `black <targets>`

4. Validate formatting completed.
- Re-run formatter in check mode if available:
  - Ruff: `ruff format --check <targets>`
  - Black: `black --check <targets>`
- Ensure no formatter errors remain.

5. Safety check after formatting.
- If backend code changed, run backend tests:
  - `cd /Users/ivanuzunov/Projects/MusicLover/backend && /Users/ivanuzunov/Projects/MusicLover/backend/.venv/bin/python -m pytest -q`
- If failures appear after pure formatting, investigate import side effects or accidental edits.

## Decision Points
- Changed-files vs full-tree:
  - Use changed-files for quick feedback.
  - Use full-tree before final handoff or PR merge.
- Ruff vs Black/isort:
  - Ruff-first when available for speed and consistency.
  - Black/isort when Ruff is not installed.
- Format-only vs format+autofix:
  - Format-only for minimal change risk.
  - Add autofix lint when codebase quality cleanup is desired.

## Completion Criteria
- All targeted Python files are formatted successfully.
- Formatter check mode passes (no further changes needed).
- Backend tests pass after formatting for backend-touched code.
- Any installed formatter dependencies are recorded in project requirements/config if intended to be team standard.

## Reporting Template
- Python files formatted:
- Formatter stack used:
- Commands executed:
- Formatter check status:
- Backend test status:
- Notes (tool installs/config updates):
