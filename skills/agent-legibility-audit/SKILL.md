---
name: agent-legibility-audit
description: Audit how legible a repository is for coding agents across discoverability, documentation, rules automation, validation loops, observability, and debt tracking. Use when an agent struggles to execute tasks, before starting an AI-heavy sprint, or when preparing a repo for hackathon throughput.
---

# Agent Legibility Audit

## Overview

Evaluate whether a repository is understandable and operable for coding agents.
Produce a prioritized remediation list instead of abstract advice.

## Workflow

1. Set the target repository path.
2. Run `scripts/audit_legibility.py` to generate a report.
3. Review failures first, warnings second.
4. Convert top findings into small implementation tasks.
5. Re-run the audit after each batch of fixes.

## Quick Start

```bash
python3 scripts/audit_legibility.py --repo /path/to/repo --output /path/to/repo/docs/references/agent-legibility-report.md
```

Run without `--output` to print the report directly.

## Output Contract

Generate a Markdown report that includes:

- Overall score and percentage.
- Check-by-check status table with evidence and remediation.
- Prioritized action list (`P0` before `P1`).

## Resource Guide

Read `references/checklist.md` for:

- Criteria used in scoring.
- Common failure modes.
- Canonical remediation actions.

## Guardrails

Prefer objective repository evidence over subjective opinion.
Do not block on perfect scoring; close P0 gaps first and iterate.
