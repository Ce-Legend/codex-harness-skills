#!/usr/bin/env python3
"""Bootstrap a minimal AI-native repository scaffold."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from textwrap import dedent


DIRECTORIES = [
    "docs/design-docs",
    "docs/product-specs",
    "docs/exec-plans",
    "docs/references",
    "plans",
    "tech-debt-tracker",
]


FILE_TEMPLATES = {
    "AGENTS.md": dedent(
        """\
        # AGENTS

        ## Repository Map
        - Architecture: `ARCHITECTURE.md`
        - Product behavior: `PRODUCT.md`
        - Engineering constraints: `RULES.md`
        - Execution plans: `docs/exec-plans/`
        - Design docs: `docs/design-docs/`
        - Product specs: `docs/product-specs/`
        - Technical references: `docs/references/`
        - Technical debt log: `tech-debt-tracker/`

        ## Working Rules
        - Keep diffs small and reviewable.
        - Record decisions in repo docs, not chat-only messages.
        - Turn recurring rules into lint/test/check automation.
        - Update plans and debt logs when architecture changes.
        """
    ),
    "ARCHITECTURE.md": dedent(
        """\
        # Architecture

        ## System Summary
        Describe the core modules and their responsibilities for __PROJECT_NAME__.

        ## Dependency Direction
        Define allowed dependency flow between layers/modules.

        ## Runtime Boundaries
        Note process boundaries, data boundaries, and external integrations.
        """
    ),
    "PRODUCT.md": dedent(
        """\
        # Product Rules

        ## Product Goal
        State the primary user outcome for __PROJECT_NAME__.

        ## Core Flows
        List key user flows and expected outcomes.

        ## Non-Negotiable Behaviors
        Document business rules that cannot regress.
        """
    ),
    "RULES.md": dedent(
        """\
        # Engineering Rules

        ## Rule Format
        Write each rule with:
        - Rule statement
        - Why it exists
        - Enforcement (lint/test/check/manual)

        ## Initial Rules
        - Keep module dependencies aligned with architecture boundaries.
        - Use structured logging for production paths.
        - Keep files focused and avoid oversized modules.
        - Require tests for behavior changes.
        """
    ),
    "docs/design-docs/README.md": dedent(
        """\
        # Design Docs

        Store design rationale and system tradeoff analyses.
        Keep each design doc scoped to one decision.
        """
    ),
    "docs/product-specs/README.md": dedent(
        """\
        # Product Specs

        Store product logic and acceptance criteria.
        Make behavior explicit for both humans and agents.
        """
    ),
    "docs/exec-plans/README.md": dedent(
        """\
        # Execution Plans

        Use this directory for implementation plans with milestones and risk notes.
        Prefer one plan per substantial change stream.
        """
    ),
    "docs/references/README.md": dedent(
        """\
        # References

        Store API references, domain notes, and integration details.
        Keep reference docs factual and linkable.
        """
    ),
    "plans/README.md": dedent(
        """\
        # Plans

        Keep short tactical plans here when a full design doc is unnecessary.
        Archive or promote completed plans to `docs/exec-plans/` as needed.
        """
    ),
    "tech-debt-tracker/README.md": dedent(
        """\
        # Technical Debt Tracker

        Track debt items with:
        - Impact
        - Scope
        - Proposed fix
        - Priority
        - Owner
        """
    ),
}


@dataclass
class Operation:
    path: Path
    action: str


def ensure_directory(path: Path, dry_run: bool) -> str:
    if path.exists():
        return "exists"
    if dry_run:
        return "create"
    path.mkdir(parents=True, exist_ok=True)
    return "create"


def write_file(path: Path, content: str, overwrite: bool, dry_run: bool) -> str:
    if path.exists() and not overwrite:
        return "skip"
    if dry_run:
        return "write"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return "write"


def render_template(template: str, project_name: str) -> str:
    return template.replace("__PROJECT_NAME__", project_name)


def bootstrap_repo(repo: Path, overwrite: bool, dry_run: bool, project_name: str) -> list[Operation]:
    operations: list[Operation] = []

    for relative_dir in DIRECTORIES:
        target_dir = repo / relative_dir
        status = ensure_directory(target_dir, dry_run)
        operations.append(Operation(target_dir, status))

    for relative_path, template in FILE_TEMPLATES.items():
        target_file = repo / relative_path
        content = render_template(template, project_name)
        status = write_file(target_file, content, overwrite=overwrite, dry_run=dry_run)
        operations.append(Operation(target_file, status))

    return operations


def print_summary(operations: list[Operation], dry_run: bool) -> None:
    verb = "Planned" if dry_run else "Applied"
    print(f"{verb} operations:")
    for operation in operations:
        print(f"- {operation.action.upper():6} {operation.path}")

    created = sum(1 for op in operations if op.action in {"create", "write"})
    skipped = sum(1 for op in operations if op.action in {"skip", "exists"})
    print(f"\nSummary: {created} created/written, {skipped} unchanged.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Bootstrap a minimal AI-native repository scaffold.")
    parser.add_argument("--repo", required=True, help="Path to an existing repository.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite scaffold files when they exist.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing files.")
    parser.add_argument("--project-name", default="", help="Display name used inside generated templates.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo = Path(args.repo).resolve()
    if not repo.exists() or not repo.is_dir():
        print(f"Error: repository path does not exist or is not a directory: {repo}")
        return 1

    project_name = args.project_name.strip() or repo.name
    operations = bootstrap_repo(
        repo=repo,
        overwrite=args.overwrite,
        dry_run=args.dry_run,
        project_name=project_name,
    )
    print_summary(operations, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
