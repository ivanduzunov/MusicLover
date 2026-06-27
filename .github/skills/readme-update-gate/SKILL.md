---
name: readme-update-gate
description: 'Update project documentation README files after code changes. Use for backend, frontend, testing, skills, setup, API, and workflow updates to keep docs accurate and release-ready.'
argument-hint: 'Describe what changed and which README files should be updated (root, frontend, backend, or all).'
---

# README Update Gate

## Outcome
Enforce a repeatable documentation gate so README files always reflect the current implementation, testing, setup, and developer workflows after changes.

## When To Use
- Any feature/refactor/fix that changes behavior, architecture, setup, or commands
- Any new test suites, test commands, or quality gates
- Any new reusable workflow skills under .github/skills/
- Any API endpoint or auth-flow changes
- Before final handoff, PR submission, or release preparation

## Inputs
- Summary of code changes
- Scope of documentation update: root README only, module README only, or both
- Audience preference: quick usage notes vs full technical detail

## Procedure
1. Identify impacted documentation scope.
- If change spans frontend and backend, update root README.
- If change is frontend-only, update frontend/README.md and root README summary if needed.
- If change is backend-only and backend README exists, update it plus root README summary.

2. Extract documentation deltas from implemented changes.
- Added/changed features
- Setup/runtime command changes
- Test framework and commands
- New skills/automation workflows
- API endpoint additions/removals/contract changes

3. Apply updates in affected README files.
- Keep structure consistent and easy to scan.
- Prefer concrete runnable commands over abstract notes.
- Keep claims factual and aligned with repository state.

4. Verify correctness against project files.
- Cross-check scripts/commands in package.json, requirements, and run entrypoints.
- Ensure referenced skills exist under .github/skills/.
- Ensure endpoint/docs links and port defaults match current code.

5. Final quality pass.
- Remove outdated template/boilerplate text.
- Ensure testing and verification sections are present and current.
- Ensure docs mention new developer workflow gates when introduced.

## Decision Points
- Minimal update vs full rewrite:
  - Minimal: small bugfix with localized impact.
  - Full: major feature, architecture, testing, or workflow changes.
- Single README vs multi-README update:
  - Single: isolated module change.
  - Multi: cross-layer change (frontend + backend + tooling).
- Detail level:
  - Quick-start focused for onboarding docs.
  - Deep technical sections for architecture/process docs.

## Completion Criteria
- All impacted README files are updated and internally consistent.
- Setup and test commands are copy-paste runnable.
- New skills/testing workflows are documented when relevant.
- No stale template text remains in edited README files.

## Reporting Template
- README files updated:
- Change areas documented (features/setup/testing/skills/API):
- Commands verified:
- Notes or assumptions:
