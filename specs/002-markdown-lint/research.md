# Research Notes: Markdown Linting Enforcement

## Decision: Lint engine and config strategy

- **Decision**: Use PyMarkdown (`pymarkdownlnt`) as the single Markdown linter with a repo-root config file (JSON/YAML supported) tracked in VCS, starting from the documented defaults and adjusting rules only where project style requires it.
- **Rationale**: Aligns with the requested tool, provides deterministic rule enforcement, and keeps rule evolution reviewable alongside code.
- **Alternatives considered**: `markdownlint-cli2` (JS ecosystem; diverges from requested tool), `mdformat` (formatter-first; less granular lint rules), `pymarkdown` with ad-hoc command flags (harder to audit and share).

## Decision: Local enforcement path

- **Decision**: Integrate PyMarkdown via `pre-commit` to lint only staged Markdown files on commit, with a documented command to lint all Markdown when needed.
- **Rationale**: Keeps commit latency low while ensuring changed Markdown is conformant; provides a single opt-in command for full sweeps when required.
- **Alternatives considered**: Always lint the entire repo on every commit (slower, discourages adoption), manual lint commands only (relies on human discipline, higher miss risk).

## Decision: CI gating approach

- **Decision**: Add a CI lint job that runs PyMarkdown across the repository (or diff-aware if supported by the CI runner) and blocks merges on failure; publish logs as artifacts.
- **Rationale**: Enforces conformity on shared branches and matches success criteria for automated gating.
- **Alternatives considered**: Rely solely on pre-commit without CI (risk of bypass), use a different CI linter (diverges from requested tool and doubles maintenance).

## Decision: Exemptions and generated content

- **Decision**: Document allowed ignore patterns (e.g., generated or third-party Markdown) in the PyMarkdown config, keeping the list minimal, reviewed, and justified in contributor docs.
- **Rationale**: Prevents unavoidable false positives while maintaining visibility and review of exemptions.
- **Alternatives considered**: No exemptions (blocks generated content), ad-hoc ignores in CI scripts (less discoverable, easy to drift).

## Decision: Baseline and performance handling

- **Decision**: Run an initial full-repo lint, fix violations, and capture a baseline runtime; keep the pre-commit hook scoped to staged files to maintain sub-30s performance expectations.
- **Rationale**: Establishes a clean baseline so gating is reliable, and respects the performance target from the feature spec.
- **Alternatives considered**: Defer cleanup until after enabling gating (would cause persistent CI failures), disable staged-only mode (slower commits).
