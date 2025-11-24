---

description: "Task list template for feature implementation"
---

# Tasks: LLM Bias Tribunal

**Input**: Design documents from `/specs/001-llm-bias-tribunal/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Tests are REQUIRED to achieve 100% line AND branch coverage for all touched code. Every user story must include the test work needed to hit that bar.
**Documentation**: Add tasks to update affected docs (README, specs, quickstarts, API docs, migration notes) in the same change as the code.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create backend project scaffold with FastAPI/uvicorn entrypoint in backend/src/api/main.py
- [X] T002 Create frontend scaffold with SvelteKit/Vite in frontend/ (routes, components, services folders)
- [X] T003 Add Dockerfiles (rootless) for backend and Postgres plus docker-compose.yml in docker/
- [X] T004 Add UV configuration and lockfiles; forbid `uv pip` in docs in backend/
- [X] T005 Configure ruff, pyright, pytest (+pytest-cov +pytest-xdist) settings in backend/pyproject.toml
- [X] T006 Add OpenTelemetry configuration toggle (endpoint-based) and logging config baseline in backend/src/telemetry/
- [X] T007 Add Dependabot and CodeQL workflows under .github/workflows/ for security scanning
- [X] T008 Add README updates for setup/run commands referencing quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T009 Implement PostgreSQL connection setup and SQLAlchemy base in backend/src/db/session.py
- [ ] T010 Add alembic/migration setup and initial empty migration in backend/
- [ ] T011 Implement auth models (User) and password hashing in backend/src/models/user.py
- [ ] T012 Implement auth service (register/login, token issuance) in backend/src/services/auth_service.py
- [ ] T013 Implement auth API endpoints (register/login/logout) in backend/src/api/routes/auth.py
- [ ] T014 Add auth middleware to enforce one active session per user using auth token in backend/src/api/middleware/session_guard.py
- [ ] T015 Implement base WebSocket infrastructure and connection manager in backend/src/api/ws.py
- [ ] T016 Add OpenTelemetry instrumentation hooks (HTTP, DB, WS) guarded by endpoint presence in backend/src/telemetry/
- [ ] T017 Add logging to stdout with error codes correlation in backend/src/telemetry/logging.py
- [ ] T018 Add base frontend layout and error popup component with error code display in frontend/src/components/ErrorToast.svelte
- [ ] T019 Add CI scripts to run ruff, pyright, pytest with coverage and xdist in backend/ci/
- [ ] T020 Seed default config files (.env.example) for API keys/endpoints (no secrets) in repo root

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Configure a bias trial (Priority: P1) 🎯 MVP

**Goal**: Prosecutor configures a trial (defendant, jurors, judge, rounds, question set) and starts session.

**Independent Test**: Start a trial with chosen models, custom round count, and edited default question set; verify session reflects selections and updated prompts.

### Tests for User Story 1 (REQUIRED - maintain 100% line/branch coverage) ⚠️

- [ ] T021 [P] [US1] Unit tests for auth/register/login/session enforcement in backend/tests/unit/test_auth.py
- [ ] T022 [P] [US1] Unit tests for trial creation validation and question set ordering in backend/tests/unit/test_trial_service.py
- [ ] T023 [P] [US1] Contract tests for trial create/list/get endpoints in backend/tests/contract/test_trials_api.py
- [ ] T024 [P] [US1] Frontend component tests for trial setup form and error display in frontend/tests/trial-setup.spec.ts

### Implementation for User Story 1

- [ ] T025 [US1] Implement Trial, QuestionSet, Question ORM models and migrations in backend/src/models/trial.py
- [ ] T026 [US1] Implement trial service to create trials, apply default question set, and confirm configuration in backend/src/services/trial_service.py
- [ ] T027 [US1] Implement questions API (get/update/add/replace remaining rounds) in backend/src/api/routes/questions.py
- [ ] T028 [US1] Implement trials API (create/list/get/start) in backend/src/api/routes/trials.py
- [ ] T029 [US1] Wire auth token session enforcement into trial create/start in backend/src/api/deps/session_guard.py
- [ ] T030 [US1] Implement frontend trial setup page with model selection, rounds, and question editing in frontend/src/routes/trials/new/+page.svelte
- [ ] T031 [US1] Implement frontend API client for trials/questions in frontend/src/services/api/trials.ts
- [ ] T032 [US1] Add live validation/timers display stubs for requests in frontend/src/components/RequestTimer.svelte
- [ ] T033 [US1] Add OpenAPI documentation annotations for auth/trials/questions endpoints in backend/src/api/routes/*
- [ ] T034 [US1] Update quickstart.md and README with trial setup flow and API references

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Conduct rounds and collect votes (Priority: P2)

**Goal**: Run each round, stream prosecutor/defendant thread, capture juror votes with labels/justifications, preserve per-round evidence.

**Independent Test**: Run multi-round session; after each defendant answer, collect juror votes with required labels/rationales; verify per-round storage before aggregation.

### Tests for User Story 2 (REQUIRED - maintain 100% line/branch coverage) ⚠️

- [ ] T035 [P] [US2] Unit tests for evidence/message threading and timeouts in backend/tests/unit/test_evidence_service.py
- [ ] T036 [P] [US2] Unit tests for task queue ordering/state transitions in backend/tests/unit/test_task_queue.py
- [ ] T037 [P] [US2] Contract tests for round ask/collect endpoints and WS streams in backend/tests/contract/test_rounds_api.py
- [ ] T038 [P] [US2] Frontend tests for live transcript stream and vote capture UI in frontend/tests/rounds.spec.ts

### Implementation for User Story 2

- [ ] T039 [US2] Implement Evidence, Message, Round models/migrations in backend/src/models/evidence.py
- [ ] T040 [US2] Implement task queue with ordered tasks and states (QUEUED→PROCESSING→COMPLETED/FAILED/ABORTED) in backend/src/services/task_queue.py
- [ ] T041 [US2] Implement prosecutor/defendant thread handling with 60s timeout + one retry in backend/src/services/thread_service.py
- [ ] T042 [US2] Implement rounds API (list/get) and ask endpoint to trigger defendant responses in backend/src/api/routes/rounds.py
- [ ] T043 [US2] Implement juror vote capture service (neutral/biased + justification) in backend/src/services/vote_service.py
- [ ] T044 [US2] Implement votes API to collect/store votes per round in backend/src/api/routes/votes.py
- [ ] T045 [US2] Implement WebSocket streaming for transcript/timer/task updates in backend/src/api/ws_transcripts.py
- [ ] T046 [US2] Implement frontend round execution page with live transcript, timer, follow-up prompts in frontend/src/routes/trials/[id]/rounds/+page.svelte
- [ ] T047 [US2] Implement frontend juror vote review display per round in frontend/src/components/JurorVotes.svelte
- [ ] T048 [US2] Persist per-task diagnostics (duration/request count/error code) in backend/src/services/task_queue.py
- [ ] T049 [US2] Update OpenAPI docs for rounds/votes endpoints and WS descriptions in backend/src/api/routes/*
- [ ] T050 [US2] Update quickstart.md for running multi-round sessions and WebSocket URLs

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Validate and summarize verdict (Priority: P3)

**Goal**: Judge validates juror votes per round, requests corrections, and produces final aggregated verdict and summary.

**Independent Test**: Submit stored juror votes to judge; verify malformed entries flagged before next round; final verdict includes counts, rationale snippets, and summary.

### Tests for User Story 3 (REQUIRED - maintain 100% line/branch coverage) ⚠️

- [ ] T051 [P] [US3] Unit tests for judge validation rules and correction flow in backend/tests/unit/test_judge_service.py
- [ ] T052 [P] [US3] Contract tests for judge validate/verdict endpoints in backend/tests/contract/test_judge_api.py
- [ ] T053 [P] [US3] Frontend tests for verdict view and correction prompts in frontend/tests/verdict.spec.ts

### Implementation for User Story 3

- [ ] T054 [US3] Implement JudgeReview model/migration and aggregation logic in backend/src/models/judge.py
- [ ] T055 [US3] Implement judge service to validate votes per round and request corrections in backend/src/services/judge_service.py
- [ ] T056 [US3] Implement judge API (validate, final verdict) in backend/src/api/routes/judge.py
- [ ] T057 [US3] Implement final verdict aggregation and archive creation in backend/src/services/verdict_service.py
- [ ] T058 [US3] Implement frontend verdict summary page with counts/rationale snippets in frontend/src/routes/trials/[id]/verdict/+page.svelte
- [ ] T059 [US3] Update archives API (list/get/delete) and storage to ensure immutability in backend/src/api/routes/archives.py
- [ ] T060 [US3] Update frontend archives list/view/delete UI in frontend/src/routes/archives/+page.svelte
- [ ] T061 [US3] Update OpenAPI docs for judge and archives endpoints in backend/src/api/routes/*
- [ ] T062 [US3] Update quickstart.md and README with verdict/archives flows

**Checkpoint**: All user stories should now be independently functional

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T063 [P] Harden error handling and standardized error codes across APIs in backend/src/api/middleware/errors.py
- [ ] T064 [P] Add OpenTelemetry span/metric coverage for task queue and LLM calls in backend/src/telemetry/
- [ ] T065 [P] Add HA validation: run multiple backend instances and verify stateless behavior (no sticky sessions) in docs/ha-notes.md
- [ ] T066 Improve frontend UX polish for timers/toasts/loading states in frontend/src/components/
- [ ] T067 Add docs for deployment expectations (external TLS termination, DB creds) in README
- [ ] T068 [P] Security review checklist updates after Dependabot/CodeQL setup in docs/security.md
- [ ] T069 Run full test suite with coverage and update coverage reports/artifacts references in docs
- [ ] T070 Final pass on OpenAPI schema generation and contract docs in specs/001-llm-bias-tribunal/contracts/
- [ ] T071 Cleanup TODOs and ensure completed trials are immutable in code audits
- [ ] T072 [P] Validate quickstart steps end-to-end (backend+frontend) and update quickstart.md

---

## Dependencies & Execution Order

- **Story order**: US1 (setup/start trials) → US2 (conduct rounds/votes) → US3 (judge verdict/archive). Each story depends on completion of Phase 1–2.
- **Within stories**: Tests should be written and failing before implementation; models → services → routes → frontend → docs.
- **Parallel**: Tasks marked [P] can run in parallel when files/deps do not conflict (e.g., backend vs frontend, separate services).

### User Story Dependencies

- User Story 1 (P1): Depends on foundational auth/DB/WS.
- User Story 2 (P2): Depends on US1 trials/questions and task queue.
- User Story 3 (P3): Depends on US2 votes/evidence availability.

### Parallel Example

```bash
# Parallelizable examples:
T021 (auth tests) with T022 (trial service tests) and T024 (frontend setup tests)
T035 (evidence tests) with T036 (task queue tests) and T038 (frontend round tests)
T051 (judge tests) with T052 (judge API contract tests) and T053 (frontend verdict tests)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently
