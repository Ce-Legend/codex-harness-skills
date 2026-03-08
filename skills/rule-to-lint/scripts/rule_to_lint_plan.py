#!/usr/bin/env python3
"""Map natural-language rules to lint/test/check recommendations."""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path


STACKS = {"node", "python", "go", "generic"}


@dataclass
class Recommendation:
    category: str
    enforcement: str
    tool: str
    implementation: str
    failure_message: str


def extract_rules_from_text(content: str) -> list[str]:
    rules: list[str] = []
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            continue
        line = re.sub(r"^[-*+]\s+", "", line)
        line = re.sub(r"^\d+\.\s+", "", line)
        line = line.strip()
        if len(line) < 6:
            continue
        rules.append(line)
    deduped: list[str] = []
    seen: set[str] = set()
    for rule in rules:
        key = rule.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(rule)
    return deduped


def contains_any(text: str, keywords: tuple[str, ...]) -> bool:
    lower = text.lower()
    return any(keyword in lower for keyword in keywords)


def pick_stack_value(stack: str, node: str, python: str, go: str, generic: str) -> str:
    if stack == "node":
        return node
    if stack == "python":
        return python
    if stack == "go":
        return go
    return generic


def recommend(rule: str, stack: str) -> Recommendation:
    if contains_any(rule, ("dependency direction", "layer", "boundary", "依赖方向", "分层", "模块边界")):
        return Recommendation(
            category="Architecture boundaries",
            enforcement="lint",
            tool=pick_stack_value(
                stack,
                "dependency-cruiser + eslint-plugin-boundaries",
                "import-linter",
                "golangci-lint(depguard) or go-arch-lint",
                "custom dependency graph check script",
            ),
            implementation="Define allowed import edges and fail CI on forbidden dependencies.",
            failure_message="Dependency direction violation: import crosses forbidden module boundary.",
        )

    if contains_any(rule, ("console.log", "debug print", "print(", "禁止调试日志", "no console")):
        return Recommendation(
            category="Logging hygiene",
            enforcement="lint",
            tool=pick_stack_value(
                stack,
                "ESLint no-console",
                "ruff T201 (flake8-print rule set)",
                "golangci-lint forbidigo",
                "grep-based check for debug logging calls",
            ),
            implementation="Block debug output in committed code and allow explicit exceptions only.",
            failure_message="Debug logging is forbidden in committed code; use approved logger wrapper.",
        )

    if contains_any(rule, ("structured log", "结构化日志", "request_id", "trace_id")):
        return Recommendation(
            category="Structured observability",
            enforcement="check",
            tool=pick_stack_value(
                stack,
                "custom ESLint rule + logger abstraction",
                "custom AST check + logging adapter",
                "custom go vet analyzer or grep gate",
                "custom static check script",
            ),
            implementation="Require logger API with key-value fields for correlation IDs.",
            failure_message="Log event missing structured fields (for example request_id or trace_id).",
        )

    if contains_any(rule, ("naming", "命名", "snake_case", "camelCase", "PascalCase")):
        return Recommendation(
            category="Naming conventions",
            enforcement="lint",
            tool=pick_stack_value(
                stack,
                "@typescript-eslint/naming-convention",
                "ruff pep8-naming (N rules)",
                "golangci-lint revive/stylecheck",
                "custom naming regex checks",
            ),
            implementation="Configure naming rules by symbol type and enforce in CI.",
            failure_message="Naming convention violation; rename symbol to match project standard.",
        )

    if contains_any(rule, ("file size", "max lines", "文件行数", "单文件", "oversized file")):
        return Recommendation(
            category="File size limits",
            enforcement="lint",
            tool=pick_stack_value(
                stack,
                "ESLint max-lines",
                "custom line-count script (ruff does not enforce file max-lines directly)",
                "custom line-count script in CI",
                "custom line-count check script",
            ),
            implementation="Set max file lines threshold and require module split when exceeded.",
            failure_message="File exceeds maximum lines threshold; split module into focused units.",
        )

    if contains_any(rule, ("test", "测试", "coverage", "回归")):
        return Recommendation(
            category="Test requirements",
            enforcement="test",
            tool=pick_stack_value(
                stack,
                "vitest/jest + changed-files test policy in CI",
                "pytest + changed-files test policy in CI",
                "go test + changed-packages policy in CI",
                "project test runner + CI gate",
            ),
            implementation="Require tests for behavior changes and block merges when tests are absent.",
            failure_message="Behavior change detected without sufficient automated tests.",
        )

    if contains_any(rule, ("todo", "fixme", "临时", "hack")):
        return Recommendation(
            category="Code hygiene markers",
            enforcement="check",
            tool=pick_stack_value(
                stack,
                "ESLint no-warning-comments",
                "ruff TD/FIXME rule sets or grep check",
                "grep check in CI",
                "grep check in CI",
            ),
            implementation="Allow TODO/FIXME only with owner and tracking ID.",
            failure_message="Untracked TODO/FIXME found; link to debt item or remove marker.",
        )

    if contains_any(rule, ("secret", "token", "key", "credential", "密钥", "凭据")):
        return Recommendation(
            category="Secret protection",
            enforcement="check",
            tool=pick_stack_value(
                stack,
                "gitleaks",
                "gitleaks",
                "gitleaks",
                "gitleaks",
            ),
            implementation="Run secret scan in pre-commit and CI with repo-specific allowlist policy.",
            failure_message="Potential secret detected; remove credential and rotate if exposed.",
        )

    if contains_any(rule, ("type safety", "no any", "类型安全", "typing")):
        return Recommendation(
            category="Type safety",
            enforcement="lint",
            tool=pick_stack_value(
                stack,
                "TypeScript strict mode + @typescript-eslint/no-explicit-any",
                "mypy + pyright + ruff annotations checks",
                "go vet + staticcheck",
                "language-specific strict type checker",
            ),
            implementation="Enable strict type checks and fail on unsafe bypass patterns.",
            failure_message="Type safety rule violated; remove unsafe type bypass and add explicit types.",
        )

    if contains_any(rule, ("timeout", "retry", "reliability", "重试", "超时")):
        return Recommendation(
            category="Reliability policy",
            enforcement="test",
            tool=pick_stack_value(
                stack,
                "integration tests + resilience utility wrappers",
                "integration tests + resilience utility wrappers",
                "integration tests + resilience utility wrappers",
                "integration tests + reliability harness",
            ),
            implementation="Codify timeout and retry behavior with tests for degraded dependency scenarios.",
            failure_message="Reliability policy violation: missing timeout/retry behavior for external calls.",
        )

    return Recommendation(
        category="Custom policy",
        enforcement="check",
        tool="custom script or lightweight AST rule",
        implementation="Define a deterministic pass/fail condition and enforce it in CI.",
        failure_message="Policy violation detected by custom check.",
    )


def escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def build_report(rules: list[str], stack: str) -> str:
    lines: list[str] = []
    lines.append("# Rule-to-Lint Mapping Plan")
    lines.append("")
    lines.append(f"- Stack: `{stack}`")
    lines.append(f"- Input rules: {len(rules)}")
    lines.append("")
    lines.append("| # | Rule | Category | Enforcement | Tool | Implementation | Failure message |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- |")

    for index, rule in enumerate(rules, start=1):
        rec = recommend(rule, stack)
        lines.append(
            "| {idx} | {rule} | {category} | {enforcement} | {tool} | {impl} | {msg} |".format(
                idx=index,
                rule=escape_cell(rule),
                category=escape_cell(rec.category),
                enforcement=escape_cell(rec.enforcement),
                tool=escape_cell(rec.tool),
                impl=escape_cell(rec.implementation),
                msg=escape_cell(rec.failure_message),
            )
        )

    lines.append("")
    lines.append("## Rollout Order")
    lines.append("")
    lines.append("1. Implement built-in lint rules with low false-positive risk.")
    lines.append("2. Add CI gating to prevent regression of enforced rules.")
    lines.append("3. Implement custom checks for policies not covered by standard tooling.")
    lines.append("4. Add clear remediation text to each failing rule for fast agent correction.")
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Map natural-language rules to lint/test/check recommendations.")
    parser.add_argument("--rules-file", help="Path to rules markdown/text file.")
    parser.add_argument("--rule", action="append", default=[], help="Single rule text (repeatable).")
    parser.add_argument("--stack", default="generic", choices=sorted(STACKS), help="Target tech stack.")
    parser.add_argument("--output", help="Optional output markdown file path.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rules: list[str] = []

    if args.rules_file:
        rules_path = Path(args.rules_file).resolve()
        if not rules_path.exists() or not rules_path.is_file():
            print(f"Error: rules file does not exist: {rules_path}")
            return 1
        content = rules_path.read_text(encoding="utf-8", errors="ignore")
        rules.extend(extract_rules_from_text(content))

    if args.rule:
        rules.extend(args.rule)

    if not rules:
        print("Error: provide at least one rule via --rules-file or --rule.")
        return 1

    report = build_report(rules, args.stack)
    if args.output:
        output = Path(args.output).resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        print(f"Wrote plan to: {output}")
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
