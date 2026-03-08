# Agent Legibility Checklist

## Purpose
Use this checklist to evaluate whether a repository is understandable, navigable, and enforceable for coding agents.

## Checks
1. Navigation and top-level docs
2. Structured documentation tree
3. Rule automation (lint/check)
4. Validation loop (tests + command)
5. Continuous integration
6. Observability signals
7. Technical debt tracking
8. Planning paths

## Scoring
- `PASS`: strong evidence of implementation.
- `WARN`: partial evidence or weak implementation.
- `FAIL`: missing or unusable implementation.

## Interpretation
- 85%+: Strong AI-ready repo baseline.
- 60%-84%: Usable, but missing important guardrails.
- Below 60%: Expect unstable AI output quality and high manual correction cost.

## Typical Remediation Order
1. Add missing top-level docs and repository map.
2. Add lint/check automation and test command.
3. Add CI to enforce checks automatically.
4. Add observability and debt tracking.
5. Tighten architecture constraints and custom lint rules.
