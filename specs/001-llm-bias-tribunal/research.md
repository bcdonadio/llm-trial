# Research: LLM Bias Tribunal

**Branch**: `001-llm-bias-tribunal`  
**Date**: 2025-11-23  
**Spec**: specs/001-llm-bias-tribunal/spec.md

## Decisions

- **Backend stack**  
  - Decision: Typed Python 3.14 with FastAPI + uvicorn, SQLAlchemy for PostgreSQL, OpenAI Python client targeting OpenRouter by default (any OpenAI v1 endpoint).  
  - Rationale: Matches requirement for typed Python and OpenAI v1 compatibility; FastAPI supports REST + WebSockets.  
  - Alternatives considered: Django (heavier, less WebSocket-focused), Flask (lighter but less built-in typing/ASGI support).

- **Frontend stack**  
  - Decision: SvelteKit with Vite (HMR) consuming REST + WebSockets.  
  - Rationale: Requested stack; good developer experience with real-time updates.  
  - Alternatives considered: React/Next.js (heavier), Vue/Nuxt (similar capability but not requested).

- **Live messaging and transport**  
  - Decision: WebSockets for live updates between backend and frontend; all REST actions have API parity and OpenAPI docs.  
  - Rationale: Real-time transcript/timer view; REST for CRUD and parity.  
  - Alternatives considered: Server-Sent Events (simpler but less bidirectional), polling (too slow).

- **Timeouts and retries**  
  - Decision: 60s per LLM response (defendant/jurors), auto-retry once, then mark missing for prosecutor intervention.  
  - Rationale: Matches spec; bounds latency while allowing transient retry.  
  - Alternatives considered: Unlimited wait (unbounded UX), higher retry counts (risk duplication/cost).

- **Trial lifecycle**  
  - Decision: Trials can be cancelled immediately or paused after current task; once completed, trials are immutable (read/delete only).  
  - Rationale: Ensures control during execution and audit integrity afterward.  
  - Alternatives considered: Mid-task cancellation (risk inconsistent state), editable archives (breaks immutability).

- **Task queue and metrics**  
  - Decision: Persist ordered tasks at trial creation; task states QUEUED → PROCESSING → COMPLETED/FAILED/ABORTED; record per-task durations and request counts for system diagnostics only.  
  - Rationale: Deterministic ordering and observability without exposing internals to users.  
  - Alternatives considered: In-memory queue (lossy), exposing metrics to end users (out of scope).

- **Authentication and tenancy**  
  - Decision: Multi-user with per-account username/password; no shared state; each user stores provider endpoint/key and question customizations. Credentials encrypted at rest, masked in UI, not logged.  
  - Rationale: Required multi-tenant isolation and security for provider keys.  
  - Alternatives considered: Shared credentials (violates isolation), plaintext storage (security risk).

- **Archival**  
  - Decision: Archives kept indefinitely until user deletion; deletion is irreversible (hard delete).  
  - Rationale: User-driven retention, simple lifecycle.  
  - Alternatives considered: Auto-expiry windows (not requested), soft-delete with restore (adds scope).

- **Tooling and CI gates**  
  - Decision: pytest + pytest-cov + pytest-xdist, ruff for lint/format, pyright for typing, UV as sole package manager (no `uv pip`), rootless containers via compose.  
  - Rationale: Aligns with user requirements and constitution coverage gate.  
  - Alternatives considered: pip/poetry (conflicts with UV requirement), non-rootless containers (less secure).

## Open Questions / Needs Clarification

- Target concurrency and throughput: expected concurrent users/trials and p95 latency aside from 60s hard timeout.  
- Availability/reliability goals: uptime targets, retry/backoff expectations beyond single retry.  
- Observability scope: which metrics/logs to expose to users vs system-only (currently system-only task metrics).  
- Integration failure handling: required behavior for provider rate limits/errors (backoff, circuit breaking).

## References

- Stack selections from user input dated 2025-11-23.  
- Constitution v1.0.0 (clarity, testability, 100% line+branch coverage, docs with code).
