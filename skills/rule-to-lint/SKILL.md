---
name: rule-to-lint
description: Translate natural-language engineering rules into enforceable lint, test, and CI checks with concrete implementation suggestions. Use when rules exist only in docs or chat, when preparing repository guardrails, or when converting architecture constraints into automated feedback.
---

# Rule To Lint

## Overview

Turn policy text into executable checks.
Prefer fast, low-risk checks first, then add custom rules where built-in tooling is insufficient.

## Workflow

1. Collect rule text from a file or direct input.
2. Run `scripts/rule_to_lint_plan.py` for a stack-specific mapping draft.
3. Review each recommendation and adjust false matches.
4. Implement quick built-in lint rules first.
5. Add CI gating and custom checks for remaining rules.

## Quick Start

```bash
python3 scripts/rule_to_lint_plan.py --rules-file /path/to/RULES.md --stack node --output /path/to/repo/docs/references/rule-to-lint-plan.md
```

Supported stacks:

- `node`
- `python`
- `go`
- `generic`

Use `--rule "..."` repeatedly if you do not have a rules file.

## Output Contract

Generate a Markdown mapping report with:

- Rule-by-rule enforcement type (`lint`, `test`, `check`).
- Suggested tool and minimal implementation hint.
- Suggested failure message for actionable feedback.
- A rollout sequence from quick wins to custom checks.

## Resource Guide

Read `references/mapping-catalog.md` when:

- You need manual mapping beyond script heuristics.
- You want examples for Node/Python/Go tooling choices.
- You need fallback patterns for custom checks.

## Guardrails

Treat generated mappings as a draft, not truth.
Validate each proposed rule in CI before broad rollout.
