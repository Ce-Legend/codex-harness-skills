# AI Repo Bootstrap Spec

## Goal
Create a minimum repository structure that makes project context discoverable and executable for coding agents.

## Required Paths
- `AGENTS.md`
- `ARCHITECTURE.md`
- `PRODUCT.md`
- `RULES.md`
- `docs/design-docs/README.md`
- `docs/product-specs/README.md`
- `docs/exec-plans/README.md`
- `docs/references/README.md`
- `plans/README.md`
- `tech-debt-tracker/README.md`

## Why These Paths
- `AGENTS.md`: repository navigation entrypoint.
- `ARCHITECTURE.md`: module boundaries and dependency direction.
- `PRODUCT.md`: behavior and business constraints.
- `RULES.md`: policy source for lint/test/check conversion.
- `docs/*`: progressive disclosure for deeper project context.
- `plans/`: tactical implementation planning.
- `tech-debt-tracker/`: explicit debt lifecycle and cleanup queue.

## First Follow-Up Edits
1. Replace placeholders in `ARCHITECTURE.md`, `PRODUCT.md`, and `RULES.md`.
2. Add one real document to each `docs/*` directory as soon as possible.
3. Convert at least two rules in `RULES.md` into automated checks.
4. Add one debt item in `tech-debt-tracker/` to establish the workflow.

## Non-Goals
- Do not define project-specific architecture details automatically.
- Do not overwrite domain decisions without explicit user approval.
