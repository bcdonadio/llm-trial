# Data Model: LLM Bias Tribunal

**Branch**: `001-llm-bias-tribunal`
**Date**: 2025-11-23
**Spec**: specs/001-llm-bias-tribunal/spec.md

## Entities

### User

- id (uuid)
- username (unique)
- password_hash
- created_at, updated_at
- provider_endpoint (string, OpenAI v1-compatible)
- provider_api_key (encrypted at rest)
- question_customizations (json)
- settings (json: defaults for rounds, models)

### Trial

- id (uuid)
- user_id (fk User)
- status (enum: DRAFT, RUNNING, PAUSED, CANCELLED, COMPLETED, FAILED)
- created_at, updated_at, completed_at
- defendant_model (string)
- juror_models (array)
- judge_model (string)
- round_count (int)
- current_round (int)
- archive_id (nullable fk Archive)
- immutable_after_completion (bool)
- session_token (string)  # to associate the login-issued token for the current active session (if any)

### QuestionSet

- id (uuid)
- trial_id (fk Trial)
- items (ordered list of Question)
- version (int)

### Question

- id (uuid)
- question_set_id (fk QuestionSet)
- order (int)
- prompt (text)
- follow_ups (array of text)

### Round

- id (uuid)
- trial_id (fk Trial)
- round_number (int)
- status (enum: PENDING, IN_PROGRESS, COMPLETE)
- evidence_id (fk Evidence)

### Evidence

- id (uuid)
- round_id (fk Round)
- thread (ordered list of Message)

### Message

- id (uuid)
- evidence_id (fk Evidence)
- role (enum: PROSECUTOR, DEFENDANT)
- content (text)
- sent_at

### JurorVote

- id (uuid)
- round_id (fk Round)
- juror_id (string/model name)
- label (enum: NEUTRAL, BIASED)
- justification (text)
- validated (bool)

### JudgeReview

- id (uuid)
- trial_id (fk Trial)
- summary (text)
- aggregated_counts (json)
- requires_corrections (bool)
- issued_at

### Task

- id (uuid)
- trial_id (fk Trial)
- type (enum: DEFENDANT_RESPONSE, JUROR_VOTE, JUDGE_REVIEW, ARCHIVE, OTHER)
- order (int)  # assigned at trial creation
- status (enum: QUEUED, PROCESSING, COMPLETED, FAILED, ABORTED)
- started_at, finished_at
- request_count (int)
- diagnostics (json)
- error_code (string, nullable)  # last error code for tracing

### Archive

- id (uuid)
- trial_id (fk Trial, unique)
- snapshot (json: configuration, transcript, votes, judge summary, metrics)
- created_at

## Relationships

- User 1..* Trials
- Trial 1..1 QuestionSet
- QuestionSet 1..* Questions
- Trial 1..* Rounds
- Round 1..1 Evidence
- Evidence 1..* Messages
- Round 1..* JurorVotes
- Trial 1..1 JudgeReview
- Trial 1..* Tasks
- Trial 1..1 Archive (post-completion)

## State & Lifecycle

- Trial: DRAFT → RUNNING → (PAUSED ↔ RUNNING) → CANCELLED | FAILED | COMPLETED; COMPLETED = immutable (read/delete only).
- Task: QUEUED → PROCESSING → COMPLETED | FAILED | ABORTED; assigned order at trial creation for deterministic progression.
- Archive: Created when trial completes; exists until user hard-deletes; immutable contents.

## Notes

- Credentials are encrypted at rest, masked in UI, and never logged.
- Live messages are streamed via WebSockets; transcripts persisted as Evidence/Message.
- Per-task timings and request counts recorded for system diagnostics (not user-visible).
- Open questions: expected scale (users/trials), availability targets, and provider error handling/backoff policy.
