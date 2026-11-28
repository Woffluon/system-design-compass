# System Design Compass Agent Briefing

<project_context>
System Design Compass is an Agent Skills package (`skills/system-design-compass/`) for system design, architecture reviews, zero-downtime migrations, postmortem remediation, and mock architecture interviews that enforces named state owners, concrete failure sequences, and pass/fail validation tests. Repository tooling under `tools/` and `tests/` uses Python 3.10+ standard-library modules only.
</project_context>

<engineering_principles>
1. Verify against repository evidence: State assumptions clearly and inspect source files, schemas, scripts, and tests before editing or making claims.
2. Keep changes surgical and simple: Modify only the files required for the request, preserve existing comments and frozen evaluation artifacts, and avoid external dependencies in the skill package or repository tooling.
3. Preserve runtime boundaries: Keep `skills/system-design-compass/` restricted to Markdown, `agents/openai.yaml`, and flat stdlib-only `scripts/*.py` files. Never introduce network, subprocess, FFI, or `eval`/`exec` calls in skill scripts.
4. Clean generated artifacts: Run Python with `-B` so `__pycache__` directories are never left inside `skills/`, `tools/`, or `tests/`.
</engineering_principles>

<repository_layout>
- `skills/system-design-compass/`: Distributable Agent Skills package (`SKILL.md`, `agents/openai.yaml`, `17` reference guides, and `2` stdlib-only verification scripts).
- `.agents/skills/system-design-compass/`: Synced workspace mirror kept byte-for-byte identical (LF line endings) via `python -B tools/validate_repo.py --fix-mirror`.
- `.agents/rules/sdc-maintenance.md`: Workspace maintenance and evaluation isolation rules.
- `tools/`: Python 3 stdlib repository validator (`validate_repo.py`), release/versioning CLI (`release_tools.py`), and blinded evaluation runners/analyzers (`evaluate_skill.py`, `evaluate_agy.py`, `compare_evals.py`, `check_acceptance.py`).
- `tests/`: Standalone `unittest` suite covering repository invariants, skill verification scripts, release packaging, evaluation isolation, and acceptance gates.
- `evals/`: Evaluation suites (`benchmark.json`, `benchmark-hard.json`, `regression.json`, `trigger-eval.json`), `cases.md`, `acceptance-2026-10-01.md`, and historical reports in `evals/results/`.
- `.github/workflows/`: Cross-platform CI (`ci.yml`) and immutable GitHub Release (`release.yml`) workflows.
</repository_layout>

<versioning_and_git>
1. Single version authority: `skills/system-design-compass/SKILL.md` (`metadata.version`) governs the package version across the `.agents/` workspace mirror, `CHANGELOG.md`, `README.md` version badge, `MARKETPLACE_LISTING.md`, and release ZIP artifacts.
2. Conventional Commit synchronization: Before committing version-bumping changes (`feat`, `fix`, `perf`, `refactor`, `build`, `security`, or `!` / `BREAKING CHANGE:`), run `python -B tools/release_tools.py prepare-version --message "<commit message>"` and add the matching section to `CHANGELOG.md`. Non-bumping commits (`docs`, `ci`, `test`, `chore`) leave the version unchanged.
3. Verify version parity before committing:
   `python -B tools/release_tools.py version --message "<exact commit message>"`
4. Keep commits atomic and preserve frozen evaluation records in `evals/artifacts/` and `evals/results/`.
</versioning_and_git>

<documentation_synchronization>
1. Mirror sync after skill edits: Any edit under `skills/system-design-compass/` requires running `python -B tools/validate_repo.py --fix-mirror`.
2. Markdown hygiene: All non-excluded Markdown files must pass `check_markdown` in `tools/validate_repo.py` (unique case-insensitive headings per file, resolving local relative links and `#anchor` slugs, and no unfinished draft placeholders).
3. Direct reference routing: Every `.md` file under `skills/system-design-compass/references/` and every `.py` script under `skills/system-design-compass/scripts/` must be linked from `skills/system-design-compass/SKILL.md`, with `SKILL.md` capped at `500` words / `300` lines and each reference capped at `2,500` words.
4. Documentation updates across `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `evals/README.md`, `assets/README.md`, and `MARKETPLACE_LISTING.md` must match exact CLI flags, file counts, and verified test counts without duplicating reference tables across files.
</documentation_synchronization>

<verification>
Run the full local verification suite from the repository root after edits:

```bash
python -B tools/validate_repo.py --fix-mirror
python -B tools/validate_repo.py
python -B tools/release_tools.py version
python -B -m unittest discover -s tests -p "test_*.py" -v
python -B tools/release_tools.py stage
python -B tools/release_tools.py verify-release
git diff --check
```

When `skills-ref` and Node.js are available, also verify package discovery and specification compliance:

```bash
agentskills validate skills/system-design-compass
npx skills@1.5.26 add . --list
```
</verification>

<security_and_release>
1. Evaluation isolation: Keep grading rubrics out of subject workspaces (`safe_path`), preserve failed/contaminated runs, and never mix providers or models in paired comparisons.
2. Clean CLI runs: `tools/evaluate_agy.py` runs inside `default-cli-project` (`CLI Project`) or an explicit `--project` without passing `--new-project`, keeping local workspace project lists clean.
3. Immutable releases: `release.yml` packages `skills/system-design-compass/` into deterministic `system-design-compass-v<version>.zip` and `system-design-compass-v<version>-SHA256SUMS.txt` artifacts on GitHub Releases without including `tools/`, `tests/`, or `evals/`.
</security_and_release>

<delegation_and_completion>
1. Subagents own disjoint file sets and follow `.agents/rules/sdc-maintenance.md`.
2. Mark work complete only after `validate_repo.py`, `release_tools.py version`, `unittest` (`tests/`), `stage` / `verify-release`, and `git diff --check` pass on the final repository state.
</delegation_and_completion>
