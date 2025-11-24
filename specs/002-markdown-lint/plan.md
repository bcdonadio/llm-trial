# Implementation Plan: Markdown Linting Enforcement

**Branch**: `002-markdown-lint` | **Date**: 2025-11-24 | **Spec**: [/specs/002-markdown-lint/spec.md](/specs/002-markdown-lint/spec.md)
**Input**: Feature specification from `/specs/002-markdown-lint/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Add repository-wide Markdown lint enforcement using PyMarkdown (`pymarkdownlnt`) configured in version control, enforced via pre-commit and CI gating with documented workflows and exemptions for generated/third-party docs.

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.14 for tooling; existing JS/TS (SvelteKit) unaffected.
**Primary Dependencies**: `pymarkdownlnt` via `pre-commit`; existing tooling (ruff, pytest) unchanged.
**Storage**: N/A (lint configuration and reports only).
**Testing**: pytest for any helper scripts; `pre-commit run` and CI lint job outputs as verification artifacts.
**Target Platform**: Developer workstations (Unix-like) and CI runners.
**Project Type**: Web app with backend (`backend/`) and frontend (`frontend/`); repo-level tooling.
**Performance Goals**: Full-repo Markdown lint completes <30s on standard dev machine; pre-commit scoped to staged Markdown.
**Constraints**: Deterministic, repeatable lint results; no network access required for linting; exemptions must be explicit and reviewable.
**Scale/Scope**: Current docs set; expect incremental growth with all tracked Markdown linted by default.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Clarity: Use a single lint engine (PyMarkdown) with centrally versioned config; pre-commit and CI steps explicitly named and documented; exemptions tracked in config files.
- Testability: Lint runs are deterministic and scriptable; any helper scripts will expose injectable paths and fixtures for pytest with 100% line/branch coverage.
- Coverage: Any new script or wrapper will include tests achieving 100% line/branch coverage with coverage reports attached in CI; pre-commit config changes validated via `pre-commit run`.
- Documentation: Quickstart and contributor docs will capture setup, commands, CI gating behavior, exemptions, and remediation guidance; spec/plan updated concurrently.
- Performance discipline: Baseline lint timing captured; no optimization beyond ensuring scoped linting for staged files and documented targeted runs until correctness is validated.

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)

<!--
  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout
  for this feature. Delete unused options and expand the chosen structure with
  real paths (e.g., apps/admin, packages/something). The delivered plan must
  not include Option labels.
-->

```text
backend/
├── src/
└── tests/

frontend/
├── src/
└── tests/

tests/                # shared or higher-level tests
.pre-commit-config.yaml
```

**Structure Decision**: Web application with backend and frontend directories plus repo-level tooling; Markdown lint config lives at repo root and applies across all tracked Markdown.

## Lint Commands & Scope

- Config: `.pymarkdown.json` at repo root applies to all tracked Markdown.
- Commit-time: `uv run pre-commit install` (once), then `pre-commit run --hook-stage commit --all-files` or let the hook run on staged `.md` files during `git commit`.
- Manual full lint: `uv run pymarkdown --config .pymarkdown.json scan .` (Makefile task to mirror this).
- Targeted lint: `pre-commit run pymarkdown --files <path1.md> <path2.md>` for selected files.
- CI: dedicated job will run full-repo lint and gate merges on failures.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations anticipated; table not required unless scope changes.

## Phase 0: Research

- Unknowns resolved: lint engine choice, config location, local enforcement scope, CI gating strategy, exemption handling, performance/baseline approach.
- Key decisions recorded in [/specs/002-markdown-lint/research.md](/specs/002-markdown-lint/research.md); no open NEEDS CLARIFICATION items remain.

## Phase 1: Design & Contracts

- Data model captured in [/specs/002-markdown-lint/data-model.md](/specs/002-markdown-lint/data-model.md) covering documents, rules, runs, violations, and exemptions.
- API contract drafted in [/specs/002-markdown-lint/contracts/markdown-lint-openapi.yaml](/specs/002-markdown-lint/contracts/markdown-lint-openapi.yaml) for lint runs, exemptions, and config visibility.
- Contributor workflow guidance drafted in [/specs/002-markdown-lint/quickstart.md](/specs/002-markdown-lint/quickstart.md) for setup, usage, CI expectations, and exemptions.
- Agent context updated via `.specify/scripts/bash/update-agent-context.sh codex` (see agent memory for recorded tooling).

## Post-Design Constitution Check

- Clarity: Single lint tool/config, documented flows, and explicit exemptions keep changes understandable.
- Testability: Lint commands are deterministic and scriptable; any helper scripts will be fully covered with pytest.
- Coverage: Commitment stands for 100% line/branch coverage on new scripts/config helpers with CI reporting.
- Documentation: Quickstart and contributor guidance are planned/drafted alongside config; docs will ship with code changes.
- Performance discipline: Baseline timing to be captured; scoped linting prevents premature optimization while respecting the <30s target.
