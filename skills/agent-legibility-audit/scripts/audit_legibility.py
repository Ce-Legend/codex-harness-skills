#!/usr/bin/env python3
"""Audit repository legibility for coding agents."""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


STATUS_SCORE = {"pass": 2, "warn": 1, "fail": 0}
STATUS_LABEL = {"pass": "PASS", "warn": "WARN", "fail": "FAIL"}
TEXT_SUFFIXES = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".md",
    ".yml",
    ".yaml",
    ".json",
    ".toml",
    ".ini",
}
LOG_KEYWORDS = ("logger", "structlog", "pino", "zap", "logrus", "request_id", "trace_id", "sentry")


@dataclass
class CheckResult:
    name: str
    status: str
    evidence: str
    remediation: str


def find_any(repo: Path, patterns: list[str]) -> list[str]:
    found: list[str] = []
    for pattern in patterns:
        for path in repo.glob(pattern):
            if path.is_file():
                found.append(str(path.relative_to(repo)))
    return sorted(set(found))


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def has_test_script(repo: Path) -> bool:
    package_json = repo / "package.json"
    if not package_json.exists():
        return False
    try:
        data = json.loads(read_text(package_json))
    except json.JSONDecodeError:
        return False
    scripts = data.get("scripts", {})
    test_value = str(scripts.get("test", "")).strip().lower()
    if not test_value:
        return False
    if "no test specified" in test_value:
        return False
    return True


def scan_for_log_keywords(repo: Path, max_files: int = 4000) -> tuple[int, int]:
    scanned = 0
    hits = 0
    for path in repo.rglob("*"):
        if scanned >= max_files:
            break
        if not path.is_file():
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        rel = str(path.relative_to(repo))
        if rel.startswith(".git/"):
            continue
        scanned += 1
        content = read_text(path).lower()
        if any(keyword in content for keyword in LOG_KEYWORDS):
            hits += 1
    return scanned, hits


def check_navigation_docs(repo: Path) -> CheckResult:
    required = ["AGENTS.md", "ARCHITECTURE.md", "PRODUCT.md", "RULES.md"]
    missing = [path for path in required if not (repo / path).exists()]
    if not missing:
        return CheckResult(
            name="Navigation and top-level docs",
            status="pass",
            evidence="All required files found.",
            remediation="Keep these docs updated when behavior or architecture changes.",
        )
    if len(missing) == 1:
        return CheckResult(
            name="Navigation and top-level docs",
            status="warn",
            evidence=f"Missing file: {missing[0]}",
            remediation="Add the missing file so agent entrypoints are complete.",
        )
    return CheckResult(
        name="Navigation and top-level docs",
        status="fail",
        evidence=f"Missing files: {', '.join(missing)}",
        remediation="Create AGENTS/ARCHITECTURE/PRODUCT/RULES docs with minimal, actionable content.",
    )


def check_structured_docs(repo: Path) -> CheckResult:
    required_dirs = ["docs/design-docs", "docs/product-specs", "docs/exec-plans", "docs/references"]
    missing = [path for path in required_dirs if not (repo / path).is_dir()]
    if not missing:
        return CheckResult(
            name="Structured documentation tree",
            status="pass",
            evidence="All expected docs directories found.",
            remediation="Keep docs scoped and avoid single giant files.",
        )
    if len(missing) <= 2:
        return CheckResult(
            name="Structured documentation tree",
            status="warn",
            evidence=f"Missing directories: {', '.join(missing)}",
            remediation="Create missing docs directories to support progressive disclosure.",
        )
    return CheckResult(
        name="Structured documentation tree",
        status="fail",
        evidence=f"Missing directories: {', '.join(missing)}",
        remediation="Create the standard docs hierarchy and place at least one starter README in each folder.",
    )


def check_rules_automation(repo: Path) -> CheckResult:
    lint_files = find_any(
        repo,
        [
            ".eslintrc",
            ".eslintrc.*",
            "eslint.config.*",
            "ruff.toml",
            ".ruff.toml",
            "pyproject.toml",
            ".golangci.yml",
            ".golangci.yaml",
            "biome.json",
        ],
    )

    has_lint_script = False
    package_json = repo / "package.json"
    if package_json.exists():
        try:
            data = json.loads(read_text(package_json))
            has_lint_script = "lint" in data.get("scripts", {})
        except json.JSONDecodeError:
            has_lint_script = False

    if lint_files or has_lint_script:
        evidence = []
        if lint_files:
            evidence.append(f"Config files: {', '.join(lint_files[:4])}")
        if has_lint_script:
            evidence.append("package.json contains lint script.")
        return CheckResult(
            name="Rule automation (lint/check)",
            status="pass",
            evidence=" ".join(evidence),
            remediation="Expand lint coverage to architecture and reliability rules.",
        )

    return CheckResult(
        name="Rule automation (lint/check)",
        status="fail",
        evidence="No clear lint/check config found.",
        remediation="Add at least one lint/check tool and wire it into local and CI workflows.",
    )


def check_validation_loop(repo: Path) -> CheckResult:
    test_indicators = find_any(
        repo,
        [
            "tests/**",
            "test/**",
            "**/*_test.py",
            "**/*.test.ts",
            "**/*.spec.ts",
            "**/*.test.js",
            "**/*.spec.js",
            "**/*_test.go",
        ],
    )
    has_test_script_value = has_test_script(repo)

    if test_indicators and has_test_script_value:
        return CheckResult(
            name="Validation loop (tests + command)",
            status="pass",
            evidence="Test files and executable test command detected.",
            remediation="Ensure tests cover high-risk behavior and guardrails.",
        )
    if test_indicators or has_test_script_value:
        return CheckResult(
            name="Validation loop (tests + command)",
            status="warn",
            evidence="Partial setup: only tests or only command found.",
            remediation="Add both test files and a reliable test command for fast feedback.",
        )
    return CheckResult(
        name="Validation loop (tests + command)",
        status="fail",
        evidence="No robust test signal detected.",
        remediation="Establish a minimal test suite and one fast test command.",
    )


def check_ci(repo: Path) -> CheckResult:
    ci_files = find_any(repo, [".github/workflows/*.yml", ".github/workflows/*.yaml", ".gitlab-ci.yml"])
    if ci_files:
        return CheckResult(
            name="Continuous integration",
            status="pass",
            evidence=f"Found CI files: {', '.join(ci_files[:4])}",
            remediation="Ensure CI includes lint and tests on pull requests.",
        )
    return CheckResult(
        name="Continuous integration",
        status="warn",
        evidence="No common CI config detected.",
        remediation="Add CI workflow to run lint/test/check gates automatically.",
    )


def check_observability(repo: Path) -> CheckResult:
    scanned, hits = scan_for_log_keywords(repo)
    if hits > 0:
        return CheckResult(
            name="Observability signals",
            status="pass",
            evidence=f"Detected logging keywords in {hits} scanned files (from {scanned} files).",
            remediation="Prefer structured fields (request_id, trace_id) in runtime logs.",
        )
    return CheckResult(
        name="Observability signals",
        status="warn",
        evidence=f"No clear logging keywords found in {scanned} scanned files.",
        remediation="Add structured logging and error correlation identifiers.",
    )


def check_debt_tracking(repo: Path) -> CheckResult:
    candidates = ["tech-debt-tracker", "docs/tech-debt", "TECH_DEBT.md", "tech-debt.md"]
    found = [candidate for candidate in candidates if (repo / candidate).exists()]
    if found:
        return CheckResult(
            name="Technical debt tracking",
            status="pass",
            evidence=f"Found debt tracking path(s): {', '.join(found)}",
            remediation="Keep debt entries prioritized and linked to remediation plans.",
        )
    return CheckResult(
        name="Technical debt tracking",
        status="warn",
        evidence="No obvious debt tracker found.",
        remediation="Create a debt tracker to avoid propagating poor patterns to agents.",
    )


def check_planning_paths(repo: Path) -> CheckResult:
    candidates = ["plans", "docs/exec-plans"]
    existing = [candidate for candidate in candidates if (repo / candidate).is_dir()]
    if len(existing) == len(candidates):
        return CheckResult(
            name="Planning paths",
            status="pass",
            evidence="Both tactical and execution-plan directories found.",
            remediation="Keep plans concise and archive completed work.",
        )
    if existing:
        return CheckResult(
            name="Planning paths",
            status="warn",
            evidence=f"Only found: {', '.join(existing)}",
            remediation="Add missing plan directory to separate tactical plans from detailed execution plans.",
        )
    return CheckResult(
        name="Planning paths",
        status="fail",
        evidence="No plan directories detected.",
        remediation="Create `plans/` and/or `docs/exec-plans/` for durable planning context.",
    )


def collect_checks(repo: Path) -> list[CheckResult]:
    return [
        check_navigation_docs(repo),
        check_structured_docs(repo),
        check_rules_automation(repo),
        check_validation_loop(repo),
        check_ci(repo),
        check_observability(repo),
        check_debt_tracking(repo),
        check_planning_paths(repo),
    ]


def build_report(repo: Path, results: list[CheckResult]) -> str:
    score = sum(STATUS_SCORE[result.status] for result in results)
    max_score = len(results) * 2
    pct = (score / max_score) * 100 if max_score else 0.0

    lines: list[str] = []
    lines.append("# Agent Legibility Audit Report")
    lines.append("")
    lines.append(f"- Repository: `{repo}`")
    lines.append(f"- Generated: {datetime.now(timezone.utc).isoformat()}")
    lines.append(f"- Score: **{score}/{max_score} ({pct:.1f}%)**")
    lines.append("")
    lines.append("## Results")
    lines.append("")
    lines.append("| Check | Status | Evidence | Remediation |")
    lines.append("| --- | --- | --- | --- |")
    for result in results:
        evidence = result.evidence.replace("|", "\\|")
        remediation = result.remediation.replace("|", "\\|")
        lines.append(
            f"| {result.name} | {STATUS_LABEL[result.status]} | {evidence} | {remediation} |"
        )

    priority: list[tuple[str, CheckResult]] = []
    for result in results:
        if result.status == "fail":
            priority.append(("P0", result))
        elif result.status == "warn":
            priority.append(("P1", result))

    lines.append("")
    lines.append("## Priority Actions")
    lines.append("")
    if not priority:
        lines.append("No P0/P1 actions. Keep the repository hygiene checks running.")
    else:
        for level, item in priority:
            lines.append(f"- {level}: **{item.name}** - {item.remediation}")

    lines.append("")
    lines.append("## Next Step")
    lines.append("")
    lines.append("Convert top P0/P1 items into small executable tasks and re-run this audit after each batch.")
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Audit repository legibility for coding agents.")
    parser.add_argument("--repo", required=True, help="Path to repository root.")
    parser.add_argument("--output", help="Optional output markdown file path.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo = Path(args.repo).resolve()
    if not repo.exists() or not repo.is_dir():
        print(f"Error: repository path does not exist or is not a directory: {repo}")
        return 1

    results = collect_checks(repo)
    report = build_report(repo, results)

    if args.output:
        output = Path(args.output).resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(report, encoding="utf-8")
        print(f"Wrote report to: {output}")
    else:
        print(report)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
