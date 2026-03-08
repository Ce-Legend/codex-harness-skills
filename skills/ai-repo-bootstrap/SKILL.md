---
name: ai-repo-bootstrap
description: Bootstrap an AI-native repository foundation with minimal navigation, architecture, product, rules, planning, and tech-debt scaffolding. Use when creating a new project, preparing a hackathon repo for agent-first coding, or retrofitting an existing repo that lacks AGENTS.md and structured docs.
---

# AI Repo Bootstrap

## Overview

Create the smallest useful repository structure for reliable AI coding workflows.
Prefer creating missing files and directories without overwriting existing project content.

## Workflow

1. Confirm the target repository path and existing structure.
2. Run `scripts/bootstrap_repo.py` with safe defaults.
3. Review created and skipped files from the command output.
4. Fill placeholders in top-level docs with project-specific decisions.
5. Keep follow-up edits small and commit in one focused change.

## Quick Start

```bash
python3 scripts/bootstrap_repo.py --repo /path/to/repo
```

Use these optional flags when needed:

- `--dry-run`: preview changes without writing files.
- `--overwrite`: replace existing scaffold files.
- `--project-name`: set a display name used in generated templates.

## Output Contract

Produce a scaffold with these paths when missing:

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

## Resource Guide

Read `references/scaffold-spec.md` when you need:

- Full rationale for each scaffolded path.
- Recommended first edits after bootstrap.
- Rules for extending the scaffold without bloating docs.

## Guardrails

Avoid replacing existing project docs unless explicitly requested.
Prefer adding missing structure over rewriting domain decisions.
