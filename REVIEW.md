# SpiderCob Code Review Template

Shared baseline for `REVIEW.md` across SpiderCob repositories and for reviewing bot-authored PRs before merge.

## 1. Correctness and Scope
- Verify the change solves the stated problem without unrelated edits, dead code, or debug artifacts.
- Check edge cases, error handling, nil/None handling, timeouts, and concurrency safety.
- Confirm backwards compatibility for public APIs, CLI flags, config schemas, and GitHub Action inputs/outputs.

## 2. Security and Secrets (SpiderCob Standard)
- No hardcoded secrets, tokens, API keys, credentials, or real PII in code, tests, or fixtures.
- Validate untrusted inputs, file paths, shell arguments, and regexes (check for ReDoS on pattern scanners).
- Review new or updated dependencies for necessity, version pinning, and known vulnerabilities.
- Check permissions, least privilege (especially GitHub Actions `permissions:`), and safe defaults.

## 3. Tests and Verification
- New behavior and bug fixes have targeted unit/integration tests covering both happy paths and failure cases.
- Existing test suites, linters, type checks, and builds pass without skipped or weakened assertions.
- Check for false-positive or false-negative regressions on DLP/CVE/security scanning rules.

## 4. Maintainability and Documentation
- Keep functions small, clear, and consistent with repo conventions.
- Update README, setup docs, config examples, or changelogs when user-facing behavior changes.

## 5. Repo-Specific Checks
- Run `pre-commit validate-manifest .pre-commit-hooks.yaml` and `python -m unittest -v` (with the Python package installed via `python -m pip install .`). For hook or packaging changes, smoke-test installation and execution in a scratch Git repo configured to use the candidate revision and synthetic staged text files.
- Keep the offline hooks (`dlp-scan-secrets-only` and `dlp-scan-critical-only`) wired to the `dlp-scan-offline` console script declared in `pyproject.toml`. Verify they scan without credentials or network access at runtime, using the pinned `dlp-patterns` dependency in secrets-only mode.
- Check the offline exit codes: 0 for clean or empty input, 1 for findings at the configured threshold (HIGH includes CRITICAL; CRITICAL excludes HIGH), and 2 for unreadable files. Test UTF-16 BOMs and private-key headers, and report only finding metadata, never matched secret values.
- Keep `dlp-scan-full` wired to the pinned `spidercob-dlp` npm dependency and verify the Node CLI entry point and flags against that version. Document that it uploads file contents and needs `SPIDERCOB_TOKEN` from the environment; never put the token in hook configuration, fixtures, or logs. Use only synthetic files for any online smoke test.
- Preserve text-file filtering and filename passing (`pass_filenames: true`). Keep the offline `--` option separator so option-like filenames are treated as paths; verify paths with spaces and independent batches under `require_serial: false`.
- Keep the README's hook IDs, setup examples, severity thresholds, and credential and upload requirements in sync with the manifest and both CLI entry points.
