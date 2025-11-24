# Tasks: Markdown Linting Enforcement

## Dependencies (User Story Order)

- US1 (P1) → US2 (P2) → US3 (P3)
- Foundational tasks must complete before any user story tasks.

## Parallel Execution Examples

- Run config creation (T002) while preparing documentation updates (T003) since they touch different files.
- In US1, hook config (T007) can be done in parallel with baseline cleanup (T008) once config exists.
- In US2, CI job wiring (T011) can proceed in parallel with log artifact setup (T012) after the lint command is defined.
- In US3, quickstart authoring (T015) can happen in parallel with docs cross-links (T016).

## Phase 1: Setup

- [X] T001 Create tasks output directory if missing at specs/002-markdown-lint/
- [X] T002 Add PyMarkdown config file at .pymarkdown.json (or equivalent) with initial rules aligned to spec
- [X] T003 Document planned lint commands and scope in specs/002-markdown-lint/plan.md if adjustments are needed

## Phase 2: Foundational

- [X] T004 Add pre-commit repo reference for pymarkdownlnt in .pre-commit-config.yaml
- [X] T005 Ensure Python tooling dependency recorded (e.g., requirements file or docs) for pymarkdownlnt installation
- [X] T006 Add make/task runner target for markdown lint (full repo) in repo root (e.g., Makefile or package script)

## Phase 3: User Story 1 (P1) – Commit-time Markdown checks

Goal: Block commits with Markdown violations and provide clear feedback.
Independent Test: With staged Markdown containing violations, commit is blocked; after fixes, commit succeeds without extra setup.
- [ ] T007 [P] [US1] Configure pre-commit hook entry named pymarkdown to lint staged *.md files in .pre-commit-config.yaml
- [ ] T008 [P] [US1] Run baseline lint, fix existing violations, and commit fixes in affected Markdown files across repo
- [ ] T009 [US1] Add contributor-facing instructions for commit-time lint flow in README or contributing guide (cite commands)
- [ ] T010 [US1] Add pytest-covered helper script (if needed) for staged-only lint execution in scripts/ or tools/ with 100% coverage

## Phase 4: User Story 2 (P2) – CI enforcement for Markdown

Goal: Fail pipeline when Markdown lint fails; pass when clean.
Independent Test: Branch with violations fails lint stage; clean branch passes without manual intervention.
- [ ] T011 [P] [US2] Add CI job to run pymarkdown lint across repo (or diff) in existing CI config (e.g., .github/workflows/*.yml)
- [ ] T012 [P] [US2] Configure CI to upload lint logs/artifacts for failures and gate merges on job status
- [ ] T013 [US2] Document CI lint stage expectations and troubleshooting in docs (e.g., contributing guide or docs/markdown-lint.md)

## Phase 5: User Story 3 (P3) – Manual linting and onboarding

Goal: Make manual lint runs simple and predictable for new contributors.
Independent Test: From clean checkout, run documented command(s) and reach passing state in under 5 minutes.
- [ ] T014 [US3] Add repo-level lint command to run PyMarkdown across all Markdown (e.g., make markdown-lint or npm/pnpm script)
- [ ] T015 [P] [US3] Author quickstart updates in specs/002-markdown-lint/quickstart.md to show setup and manual lint steps
- [ ] T016 [P] [US3] Cross-link lint instructions from README/CONTRIBUTING to quickstart or dedicated doc

## Final Phase: Polish & Cross-Cutting

- [ ] T017 Verify exemptions are documented and justified in .pymarkdown config (ignores) with rationale
- [ ] T018 Record lint baseline timing in specs/002-markdown-lint/research.md or plan.md and confirm <30s target
- [ ] T019 Confirm documentation completeness (README, contributing, CI docs) reflecting lint commands and gating
- [ ] T020 Validate pre-commit and CI lint commands produce deterministic output; adjust config or docs if discrepancies found
- [ ] T021 Ensure coverage for any helper scripts is 100% line/branch with CI report references
