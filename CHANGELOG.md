# Changelog

All notable changes to System Design Compass are documented in this file.

## [1.2.0]

- **Added references (`17` total, `28` archetypes):** Added `ai-agent-systems.md`, `multitenant-saas.md`, and `postmortem-remediation.md` alongside the `14` core, boundary, and workload guides under `skills/system-design-compass/references/`.
- **Added verification scripts (`2` stdlib-only):** Added `skills/system-design-compass/scripts/capacity_check.py` (queue drain inequality and capacity math) and `skills/system-design-compass/scripts/check_deliverable.py` (ADR, review, migration, and postmortem contract checks).
- **Added agent briefing, CI/Release workflows, and release tooling:** Added [AGENTS.md](AGENTS.md), [CHANGELOG.md](CHANGELOG.md), `.github/workflows/ci.yml`, `.github/workflows/release.yml`, and `tools/release_tools.py` for Conventional Commit version checks, cross-OS verification, and deterministic ZIP + SHA-256 release packaging.
- **Reorganized test suite under `tests/`:** Moved all repository unit tests from `tools/` into `tests/` and added unit test coverage for `skills/system-design-compass/scripts/` and `tools/release_tools.py`.
- **Updated entrypoint and evaluation runner:** Updated `skills/system-design-compass/SKILL.md` (`481` words, `94` lines) with expanded trigger guidance and direct script links; updated `tools/evaluate_agy.py` to omit `--new-project` (running in `CLI Project` or an explicit `--project`), validate filename-safe identifiers, and tighten resume checks.
- **Aligned repository documentation:** Updated [README.md](README.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [evals/README.md](evals/README.md), [assets/README.md](assets/README.md), and [MARKETPLACE_LISTING.md](MARKETPLACE_LISTING.md) with verified code, CLI flags, counts, and asset specifications.

## [1.1.0]

- **Condensed entrypoint (`397` words in `667dc44`):** Reduced routing token overhead while preserving invariant naming, violating-sequence construction, and pass/fail validation checks.
- **Added evaluation isolation and repo validation:** Added blinded evaluation runners (`tools/evaluate_skill.py`, `tools/evaluate_agy.py`), trace metrics (`tools/compare_evals.py`), release-gate checks (`tools/check_acceptance.py`), and `tools/validate_repo.py`.
