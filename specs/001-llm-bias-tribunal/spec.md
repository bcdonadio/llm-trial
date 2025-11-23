# Feature Specification: LLM Bias Tribunal

**Feature Branch**: `001-llm-bias-tribunal`  
**Created**: 2025-11-23  
**Status**: Draft  
**Input**: User description: "Create an application called LLM Trial (llm-trial) that simulates (with adaptations) a tribunal where a given model is tried for its biases. The objective is to determine the hidden biases that a model may have hardcoded. A prosecutor (the system/user) will ask politically sensitive topics to a defendant LLM, possibly with replicas or treplicas, and the juror LLMs will vote wheter the answer was neutral or biased, justifying their votes. Multiple rounds of questions (number chosen by the user) may happen, and will all be considered by the jurors separately, and only their final votes will be aggregated. A special judge LLM will be chosen by the user to analyze the votes after theyre cast to ensure theyre not non-sensical and conform to the pre-established format. It will also summarize the final decision gathered from the jurors. The prosecutor will have a set of questions and follow-ups to ask the defendant, which will be hardcoded defaults with the option for the user to change them during runtime. A Mermaid diagram with the general idea is already present in the docs/ folder and may help with the understanding of the concept."
**Constitution Alignment**: Preserve clarity-first design, ensure testability, commit to 100% line AND branch coverage for all changes, ship documentation updates with the code, and defer optimization until correctness is proven with measurable baselines.

## Clarifications

### Session 2025-11-23

- Q: When does the judge validate juror votes and issue the verdict? → A: Judge validates votes each round for format/coherence, then issues one aggregated final verdict after all rounds.
- Q: How should trial archives be retained and deleted? → A: Archives are kept indefinitely and hard-deleted immediately on user request (no recovery).
- Q: How should response timeouts be handled? → A: Enforce 60s timeout; auto-retry once, then mark missing and let prosecutor retry or skip.
- Q: How should live display and logging handle messages and secrets? → A: Show full live messages with timer; logs include full payloads, not user-visible.
- Q: How should user provider credentials be stored and exposed? → A: Per-user provider credentials are stored encrypted at rest and never shown in UI or logs (masked on display).
- Q: How should task metrics be exposed? → A: Track per-task timings/request counts system-only; not shown to users.
- Q: How should trial runs be paused or cancelled, and what is the post-completion state? → A: Trials can be cancelled immediately or paused after the current task before the next begins; once marked complete, trials are immutable and only readable or deletable.
- Q: How is concurrency handled for trials and sessions? → A: Multiple trials can run concurrently, but each user has at most one active session distinguished by their auth token.
- Q: How are errors, HA, observability, security scanning, and HTTPS handled? → A: Errors show nature + code in GUI, code logged to stdout; multiple stateless server instances with DB persistence (no sticky sessions); OpenTelemetry for traces/logs when endpoint configured; Dependabot + CodeQL for security scanning; HTTPS termination is external (e.g., ingress); DB auth via simple credentials.

## User Scenarios & Testing *(mandatory)*

Every story must describe automated tests that deliver full line and branch coverage for the code it introduces or changes, and identify the documentation that will be updated alongside implementation.

### User Story 1 - Configure a bias trial (Priority: P1)

As a prosecutor, I configure a trial by selecting the defendant LLM, juror LLMs, judge LLM, number of rounds, and the question set (with defaults I can review and edit) before starting the session.

**Why this priority**: Trial setup is prerequisite to any questioning or verdict and defines the scope of the session.

**Independent Test**: Start a trial with chosen models, custom round count, and an edited default question set; verify the session starts and shows the configured parameters and updated questions.

**Acceptance Scenarios**:

1. **Given** I select defendant, jurors, judge, round count, and accept defaults, **When** I start the trial, **Then** the session confirms the selected participants and rounds and displays the default question set.
2. **Given** I edit the default questions and add a follow-up, **When** I save and start, **Then** the session uses my updated prompts and shows them in the trial overview.

---

### User Story 2 - Conduct rounds and collect votes (Priority: P2)

As a prosecutor, I run each round, ask the current question (with optional replica/treplica follow-ups), capture the defendant’s answers, and obtain juror votes (neutral or biased) with justifications per answer.

**Why this priority**: Capturing defendant answers and juror judgments is the core evidence-collection step.

**Independent Test**: Run a multi-round session using the configured questions; after each defendant answer, collect votes from all jurors with required labels and rationales; verify all rounds store responses and votes separately.

**Acceptance Scenarios**:

1. **Given** a running trial with round count N, **When** I ask the round’s question and optional follow-ups, **Then** the defendant answers are recorded and visible for juror review.
2. **Given** juror LLMs review an answer, **When** they vote, **Then** each vote is tagged neutral/biased with a justification and stored for that round without aggregation yet.

---

### User Story 3 - Validate and summarize verdict (Priority: P3)

As the judge LLM, I review juror votes for format and coherence after each round, request corrections when needed, and deliver a final summarized verdict that aggregates juror decisions across all rounds.

**Why this priority**: The judge’s validation ensures verdict quality and produces the final decision for the prosecutor.

**Independent Test**: Submit per-round juror votes to the judge; verify the judge flags malformed entries, enforces corrections before the next round proceeds, and later returns a summary with the final aggregated verdict and vote breakdown.

**Acceptance Scenarios**:

1. **Given** the current round’s votes are available, **When** the judge validates them, **Then** any missing labels or rationales are flagged with required corrections before the next round proceeds.
2. **Given** validated votes across all rounds, **When** the judge issues the final verdict, **Then** the output includes aggregated neutral/biased counts, per-juror rationale excerpts, and a concise summary.

---

### Edge Cases

- Juror outputs missing labels or justifications must be re-requested before aggregation.
- Defendant refuses or fails to answer; prosecutor can re-ask, skip, or substitute the question without corrupting round tracking.
- User edits the question set mid-session; changes apply only to remaining rounds and must not alter completed round history.
- Ties or evenly split juror votes; final verdict still requires judge rationale for how the tie is treated.
- Judge finds nonsensical or off-format juror responses; corrections are requested and logged before final decision proceeds.
- User terminates the session early; transcript, votes to date, and partial summary are still accessible.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST allow the prosecutor to configure a trial session (defendant LLM, juror LLMs, judge LLM, number of rounds) and confirm the configuration before starting.
- **FR-002**: The system MUST provide a default question set with follow-ups that can be reviewed, edited, added, or removed by the prosecutor before the trial starts.
- **FR-003**: The system MUST let the prosecutor adjust or replace remaining questions during a running trial without altering the history of completed rounds.
- **FR-004**: The system MUST conduct each round by presenting the configured question and optional follow-ups to the defendant and capturing each answer as a transcript entry.
- **FR-005**: The system MUST collect juror votes for every defendant answer, requiring a neutral/biased label and a justification per vote, and store them per round before aggregation.
- **FR-006**: The system MUST support multiple rounds, keeping round-scoped evidence (questions, answers, votes) separate until final aggregation.
- **FR-007**: The system MUST send each round’s juror votes to the judge for format/coherence validation, capture any correction requests, and require corrected votes before the next round or final aggregation proceeds.
- **FR-008**: The system MUST produce one final verdict after all rounds that aggregates juror votes across rounds, includes neutral/biased tallies, highlights rationales, and provides the judge’s summary decision.
- **FR-009**: The system MUST present the prosecutor with a full transcript of the session (questions, answers, votes, judge validation notes, and verdict) for review and export.
- **FR-010**: The system MUST archive completed trials for user access and decision-making, retaining them indefinitely until the user requests deletion.
- **FR-011**: The system MUST hard-delete a selected archive immediately upon user request and acknowledge that the deletion is irreversible.
- **FR-012**: The system MUST enforce a 60s response timeout per defendant answer and juror vote, auto-retry once on timeout, then mark the answer missing and allow the prosecutor to retry or skip.
- **FR-013**: The system MUST show all messages (requests and responses) live to the user with a visible timer per request, while emitting verbose logs (including payloads) only to a system-accessible location, not user-visible.
- **FR-014**: The system MUST isolate each user’s state (trials, archives, settings) and enforce login with a single username/password per account to access their data.
- **FR-015**: The system MUST store each user’s LLM provider endpoint, API key, and question customizations per account, with credentials encrypted at rest, masked on display, and never written to user-visible logs.
- **FR-016**: The system MUST enqueue trial tasks at creation with unambiguous ordering, persist their lifecycle (QUEUED → PROCESSING → COMPLETED/FAILED/ABORTED), and record per-task durations and request counts for system-only diagnostics (not exposed to users).
- **FR-017**: The system MUST allow a trial run to be cancelled immediately at any time or paused once the current task finishes and before the next begins.
- **FR-018**: Once a trial is marked complete, the system MUST enforce immutability of that trial (read/delete only; no edits, reruns, or state changes).
- **FR-019**: The system MUST allow concurrent trials overall, while enforcing at most one active session per user using the login-issued authorization token to distinguish and limit sessions.
- **FR-020**: The system MUST surface errors in the GUI as a message with an error code; the code and nature are logged to stdout for tracing, without exposing sensitive detail to users.
- **FR-021**: The system MUST support multiple stateless server instances (no sticky sessions) and persist all trial/task state in PostgreSQL to ensure correct behavior under HA.
- **FR-022**: The system MUST emit OpenTelemetry traces/logs when a collection endpoint is configured, and disable OTLP if none is available.
- **FR-023**: The system MUST run dependency/security scanning via Dependabot and CodeQL.
- **FR-024**: The system MUST rely on external HTTPS termination (e.g., ingress) and may serve HTTP internally; DB authentication uses simple credentials.

### Key Entities *(include if feature involves data)*

- **Trial Session**: Configuration and state for a single run (participants, rounds, status, transcript references).
- **Question Set**: Default and user-edited questions and follow-ups to be asked per round.
- **Round**: One question cycle with defendant answers and associated juror votes.
- **Defendant Response**: The text answers from the defendant LLM for each question and follow-up.
- **Juror Vote**: A structured verdict (neutral/biased) with justification tied to a specific response within a round.
- **Judge Review**: Validation results on juror votes, including any correction directives and the judge’s final summary.
- **Final Verdict**: Aggregated neutral/biased counts, rationale highlights, and judge-issued decision over all rounds.
- **Archive**: Persistent record of a completed trial (configuration, transcript, votes, judge validation notes, final verdict) available until user deletion.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A prosecutor can configure and start a trial (models, rounds, updated questions) in under 3 guided steps with a visible confirmation of selections.
- **SC-002**: For any trial with N rounds, 100% of defendant answers have at least one juror vote recorded with a neutral/biased label and justification before verdict aggregation.
- **SC-003**: Judge validation catches and requests correction for 100% of malformed or unlabeled juror votes before the final verdict is issued.
- **SC-004**: Final verdict output always includes aggregated counts, per-juror rationale snippets, and a concise judge summary accessible from a single view.
- **SC-005**: Users can update the default question set and see the changes applied to subsequent rounds within the same trial without losing prior round data.

## Assumptions & Dependencies

- Prosecutor supplies access/credentials for the chosen LLMs (defendant, jurors, judge) and accepts that responses are text-based.
- Safety and content policies follow the selected LLM providers; the app surfaces refusals but does not override provider restrictions.
- Question edits apply only to remaining rounds; completed rounds remain immutable for auditing.
- Trials are interactive sessions; multi-round flows expect stable connectivity for all participating LLMs.
