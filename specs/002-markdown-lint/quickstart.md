# Quickstart: Markdown Linting Enforcement

## Prerequisites

- Python 3.14 available locally.
- `pre-commit` installed (`pip install pre-commit`) if not already in the environment.

## Setup

1. Install pre-commit hooks: `pre-commit install`.
2. (First-time only) Run a full lint to establish a clean baseline: `pre-commit run pymarkdown --all-files` or the documented lint command once added.

## Everyday workflow

- Before committing Markdown changes: stage files, then commit; the hook will lint staged Markdown and block on violations with rule/line details.
- To lint everything manually: run the documented full-lint command (to be added in repo docs) that invokes PyMarkdown across all Markdown files.
- To lint only changed files without committing: `pre-commit run pymarkdown --files <file1.md> <file2.md>` (supports multiple files).

## CI expectations

- CI will run the Markdown lint job across the repository (or change set) and block merges on failure.
- Lint logs will be attached to the pipeline for review; fix issues locally and rerun.

## Exemptions

- Generated or third-party Markdown paths should be added to the PyMarkdown ignore patterns with justification and reviewed in PRs.
