# Rule-to-Lint Mapping Catalog

## Purpose
Provide a practical translation layer from prose rules to enforceable automation.

## Common Categories
- Architecture boundaries
- Logging hygiene
- Structured observability
- Naming conventions
- File size limits
- Test requirements
- Code hygiene markers
- Secret protection
- Type safety
- Reliability policy

## Tooling Examples by Stack
### Node
- ESLint core rules (`no-console`, `max-lines`)
- `@typescript-eslint` rules
- `dependency-cruiser` for import boundaries
- CI gate via GitHub Actions or equivalent

### Python
- Ruff and mypy/pyright
- `import-linter` for architecture constraints
- Custom scripts for file-size and project-specific policies
- CI gate via pytest + lint checks

### Go
- `golangci-lint` bundles (`depguard`, `revive`, `forbidigo`)
- `go test` with package-level coverage thresholds
- Custom policy checks in CI for repo-specific constraints

## Mapping Quality Rules
1. Make each rule objectively testable.
2. Favor built-in lint rules over custom checks.
3. Add remediation guidance to failure output.
4. Keep false positives low enough for daily use.
5. Version control the rule source and check implementation together.

## Fallback Pattern for Unmappable Rules
When no standard tool fits:
1. Define a deterministic pass/fail condition.
2. Implement a lightweight script (grep/AST/query).
3. Wire the script into CI.
4. Provide a clear fix message in failure output.
