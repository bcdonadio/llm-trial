# API Contracts (outline) — LLM Bias Tribunal

**Branch**: `001-llm-bias-tribunal`
**Date**: 2025-11-23
**Spec**: specs/001-llm-bias-tribunal/spec.md

> REST endpoints have WebSocket counterparts for live updates where noted. OpenAPI/Swagger will be generated from FastAPI routes.

## Auth

- `POST /auth/register` — body: username, password, provider_endpoint, api_key, question_customizations; returns user profile.
- `POST /auth/login` — body: username, password; returns session/token.
- `POST /auth/logout`

## Trials

- `POST /trials` — create trial (defendant, jurors, judge, round_count, question set).
- `GET /trials` — list current user trials (filters by status).
- `GET /trials/{trial_id}` — fetch trial summary.
- `POST /trials/{trial_id}/start` — start execution.
- `POST /trials/{trial_id}/pause` — pause after current task.
- `POST /trials/{trial_id}/cancel` — cancel immediately.
- `POST /trials/{trial_id}/resume` — resume from paused.
- `DELETE /trials/{trial_id}` — delete (allowed if user-owned; completed trials delete archive).

## Questions

- `GET /trials/{trial_id}/questions` — get ordered question set.
- `PUT /trials/{trial_id}/questions` — replace remaining-round questions/follow-ups (history untouched).
- `PATCH /trials/{trial_id}/questions/{question_id}` — update question/follow-ups for remaining rounds.
- `POST /trials/{trial_id}/questions` — add question for remaining rounds.

## Rounds & Evidence

- `GET /trials/{trial_id}/rounds` — list rounds + status.
- `GET /trials/{trial_id}/rounds/{round_num}` — round detail (questions, evidence, votes).
- `WS /trials/{trial_id}/rounds/{round_num}/stream` — live prosecutor/defendant messages with timer (echoes client pings today).
- `POST /trials/{trial_id}/rounds/{round_num}/ask` — trigger defendant response for current question/follow-ups; accepts optional `duration_seconds` to apply timeout handling.

## Votes & Judge

- `POST /trials/{trial_id}/rounds/{round_num}/votes/collect` — collect juror votes (trigger LLM calls).
- `GET /trials/{trial_id}/rounds/{round_num}/votes` — list stored votes.
- `POST /trials/{trial_id}/judge/validate` — judge validates per-round votes (corrections if malformed).
- `POST /trials/{trial_id}/judge/verdict` — issue final aggregated verdict after all rounds.

## Archives

- `GET /archives` — list archives (current user).
- `GET /archives/{archive_id}` — fetch immutable archive.
- `DELETE /archives/{archive_id}` — hard delete.

## Tasks & Metrics

- `GET /trials/{trial_id}/tasks` — list tasks with status/order; includes system-only diagnostics (duration/request counts not exposed to users).
- `POST /trials/{trial_id}/tasks/{task_id}/retry` — manual retry for marked-missing responses.

## WebSockets (live UI)

- Transcript stream per trial/round.
- Task state updates (QUEUED/PROCESSING/COMPLETED/FAILED/ABORTED).
- Timer updates per request/response.

## Error Handling

- Standardized error envelope with code, message, and correlation id.
- Timeouts return explicit timeout status after one retry; prosecutor can retry/skip.
