<!--
Sync Impact Report
- Version: unversioned → 1.0.0
- Modified principles: Initialized as I. Clarity-First Code; II. Design for Testability; III. Exhaustive Automated Coverage; IV. Docs Ship with Code; V. Clarity Before Optimization
- Added sections: Core Principles, Quality Gates & Standards, Development Workflow & Review, Governance
- Removed sections: None
- Templates requiring updates: .specify/templates/plan-template.md ✅, .specify/templates/tasks-template.md ✅, .specify/templates/spec-template.md ✅
- Follow-up TODOs: None
-->
# LLM Trial Constitution

## Core Principles

### I. Clarity-First Code
- Non-negotiable: Code, configuration, and schemas must be understandable on first read with explicit naming, small composable units, and no hidden side effects.
- Non-negotiable: Reject cleverness that increases cognitive load; refactor for readability before merging.
- Rationale: Clarity reduces defect risk and accelerates onboarding, review, and future changes.

### II. Design for Testability
- Non-negotiable: Every change must expose deterministic seams (dependency injection, pure functions, controllable side effects) so behavior is isolatable in tests.
- Non-negotiable: Globals and hidden state are prohibited unless wrapped with test hooks that allow full control in automated tests.
- Rationale: Testable design enables fast, reliable verification and prevents regressions.

### III. Exhaustive Automated Coverage
- Non-negotiable: Automated tests must achieve 100% line and branch coverage for all new and changed code; coverage reports must accompany each change.
- Non-negotiable: Coverage must be meaningful—assertions validate behavior and invariants, and flaky tests are not allowed.
- Rationale: Complete coverage enforces verification of every path and minimizes latent defects.

### IV. Docs Ship with Code
- Non-negotiable: Documentation (README, specs, quickstarts, API docs, inline guidance) is updated in the same change as the code; Definition of Done includes doc review.
- Non-negotiable: Breaking changes require migration notes and changelog entries before merge.
- Rationale: Living documentation prevents drift and preserves operational knowledge.

### V. Clarity Before Optimization
- Non-negotiable: Deliver clear, correct implementations first; optimization begins only after correctness, tests, and documentation are in place and baseline metrics are recorded.
- Non-negotiable: Every optimization includes before/after measurements and must not reduce readability; added complexity demands docs and tests proving safety.
- Rationale: Premature optimization hides defects and erodes maintainability.

## Quality Gates & Standards

- Definition of Done: 100% line and branch coverage on all touched code, passing deterministic tests, updated documentation, and explicit clarity review.
- CI must fail if coverage drops below 100% for lines or branches or if coverage reports are missing; reports are stored as artifacts for reviewers.
- Each change must include a test plan mapped to affected code paths and a summary of documentation updates completed alongside the code.
- Waivers for coverage or documentation are extraordinary, time-bound, and require governance approval with documented risk and remediation date.
- Performance work must include baseline metrics, measurable goals, and evidence that clarity was preserved or improved.

## Development Workflow & Review

- Plans must show how code will remain readable, testable, and fully covered (including branches) before implementation starts.
- Tests are written before or alongside code, run locally, and reported with coverage artifacts in every review.
- Reviews block merges without clarity evidence, 100% line/branch coverage, and documentation diffs that reflect the change.
- Optimizations require documented baselines, measurement methodology, and justification that readability is not degraded; otherwise defer optimization.
- Release notes and migration guides are produced with breaking or behavior-altering changes and linked in the change description.

## Governance

- This constitution supersedes other practices; all contributions and reviews must enforce these principles and quality gates.
- Amendments require a documented rationale, version bump per semantic rules, update to Ratified/Last Amended dates, and approval from maintainers with decision records.
- Versioning policy: MAJOR for removals or incompatible governance changes; MINOR for new principles or material expansions; PATCH for clarifications that do not alter obligations.
- Compliance review: Every PR must include evidence of coverage (lines and branches), test plans, documentation updates, and clarity checks; periodic audits verify adherence.

**Version**: 1.0.0 | **Ratified**: 2025-11-23 | **Last Amended**: 2025-11-23
