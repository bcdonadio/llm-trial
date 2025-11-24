# Data Model: Markdown Linting Enforcement

## Entities

- **MarkdownDocument**
  - Attributes: path, status (clean | violating | exempt), last_checked_at, exemption_reason (optional, required if status=exempt), ownership/area (for routing fixes).
  - Relationships: has many `LintViolation` records (conceptually) from the latest lint run.

- **LintRule**
  - Attributes: rule_id, description, severity, enabled (boolean), rationale, configured_exceptions (paths/patterns).
  - Relationships: referenced by `LintViolation`.

- **LintRun**
  - Attributes: scope (staged | repository | ci), started_at, completed_at, status (pass | fail), duration_seconds, executor (pre-commit | CI job), summary_counts (files_checked, violations).
  - Relationships: produces many `LintViolation` entries linked to `MarkdownDocument`.

- **LintViolation**
  - Attributes: document_path, line, column (if provided), rule_id, message, suggested_fix, detected_at.
  - Relationships: belongs to `LintRun`; references `LintRule` and `MarkdownDocument`.

- **Exemption**
  - Attributes: document_path/glob, justification, approved_by/review_reference, expires_on (optional), scope (local | ci), created_at.
  - Relationships: affects `LintRun` evaluation and `MarkdownDocument` status.

## Notes

- Entities are conceptual to guide configuration and reporting; actual storage may be implicit in lint logs and config files.
- Baseline lint results should be captured to ensure all tracked documents move to `status=clean` before enabling gating.
