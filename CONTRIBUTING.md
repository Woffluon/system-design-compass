# Contributing

Contributions should expose a missing trade-off, catch a concrete failure sequence, reduce unnecessary context loading, or fix a verifiable technical inaccuracy.

[Contribution types](#choose-the-smallest-useful-change) · [Content standards](#content-standards) · [Repository invariants](#repository-invariants-enforced-by-validator) · [Validation workflow](#validate-the-change) · [Behavioral evidence](#show-the-behavioral-evidence) · [Pull request checklist](#prepare-the-pull-request)

## Choose the smallest useful change

| Contribution type | Required evidence |
|---|---|
| **Incorrect guarantee** | Raw fixture or scenario, the violating event sequence (crash, race, timeout, stale owner), and the corrected enforcement boundary. |
| **Missing decision support** | A realistic architecture prompt, the observed omission in model output, and the smallest guidance clause that resolves it. |
| **Context overhead** | Command-output loading traces, the irrelevant or repeated reference material, and a scoped word/reference reduction. |
| **Documentation or presentation** | The specific reader ambiguity or contradiction, verified against repository files, and a clearer structure that preserves technical meaning. |

> [!IMPORTANT]
> **Avoid speculative expansion:** Generic tutorials, vendor marketing catalogs, and unmeasured rules increase maintenance and context cost without improving decisions. Every changed instruction must trace to an observed failure or inaccuracy.

## Content standards

- Do not copy prose, diagrams, or tables from books, courses, or unlicensed repositories.
- Ground claims in official vendor documentation, engineering standards, research papers, or first-party incident and architecture reports. Cite the exact source when referencing version-sensitive limits.
- Keep [`skills/system-design-compass/SKILL.md`](skills/system-design-compass/SKILL.md) compact (currently `481` words across `94` lines; the validator ceiling is `500` words and `300` lines). Put conditional depth in the relevant file under [`skills/system-design-compass/references/`](skills/system-design-compass/references/) (each capped at `2,500` words with at least one `## ` section heading) and link it directly from `SKILL.md`.
- Define invariants, failure semantics, and validity boundaries before naming specific products.
- Preserve user control. Skill recommendations never authorize unrequested code mutations, deployments, or external network actions.
- Keep reference guidance in English while preserving the rule to respond in the requester's language.

## Repository invariants enforced by validator

The repository validator ([`tools/validate_repo.py`](tools/validate_repo.py)) enforces structural and packaging rules that the Agent Skills schema check does not cover:

| Validator check | Enforced invariant in `tools/validate_repo.py` |
|---|---|
| **Required files (`check_required_files`)** | `README.md`, `AGENTS.md`, `CHANGELOG.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `evals/cases.md`, `skills/system-design-compass/SKILL.md`, and `skills/system-design-compass/agents/openai.yaml` must exist. |
| **Entrypoint and archetype coverage (`check_skill_entrypoint`)** | `SKILL.md` must have at most `300` lines and `500` whitespace-delimited words, start with closed YAML frontmatter (`name: system-design-compass`, `license: MIT`, non-empty `description` within spec limits and without XML tags), omit `allowed-tools:`, and link directly to every `.md` file in `skills/system-design-compass/references/`. Across `references/archetypes-*.md`, numbered level-2 headings (`## 1.` through `## 28.`) must appear once each (`1..28`) in consecutive ascending order within each file. |
| **Reference budgets (`check_reference_budgets`)** | Every `.md` file in `skills/system-design-compass/references/` must be non-empty, contain at least one level-2 section heading (`## `), and have at most `2,500` whitespace-delimited words (`MAX_REFERENCE_WORDS = 2500`). |
| **Markdown and anchor hygiene (`check_markdown`)** | Across repository `.md` files (excluding `.venv/`, `.codegraph/`, `analizler/`, `artifacts/`, `evals/artifacts/`, and `.agents/` outside `.agents/skills/system-design-compass/`): no draft `TODO`/`PLACEHOLDER` bracket markers or fix-me tokens; no duplicate headings (case-insensitive) within the same file; every local relative link resolves inside the repository root; and every `#anchor` target matches a normalized `heading_slug` in the target `.md` file. |
| **Eval JSON validity (`check_eval_json`)** | Every `.json` file under `evals/` (excluding `evals/artifacts/`) must parse cleanly with `json.loads()`. |
| **Runtime surface and stdlib scripts (`check_runtime_surface`)** | Root, `agents/`, and `references/` may only contain `.md`, `.yaml`, or `.yml` files; `scripts/` may only contain flat `scripts/*.py` files, with no subdirectories in `scripts/` or `__pycache__` directories anywhere in the skill package. Each `scripts/*.py` file must pass `ast.parse`, import only Python 3 stdlib modules (`sys.stdlib_module_names` plus `__future__`), avoid relative imports, `eval()`/`exec()`, and disallowed network/subprocess/FFI modules (`subprocess`, `socket`, `http`, `urllib`, `ftplib`, `smtplib`, `telnetlib`, `xmlrpc`, `ctypes`, `webbrowser`), and be referenced in `SKILL.md`. `agents/openai.yaml` must define non-empty `interface.display_name`, `interface.short_description`, and `interface.default_prompt` naming `$system-design-compass` without declaring `dependencies:`. |
| **Workspace mirror sync (`check_workspace_mirror`)** | When `.agents/skills/system-design-compass/` exists, its distributable file set (`.md`, `.yaml`, `.yml`, and flat `scripts/*.py`), runtime surface, and exact file bytes (LF line endings) must match `skills/system-design-compass/` with no missing, out-of-sync, or extra files. |

## Validate the change

Sync the workspace mirror after any change to `skills/system-design-compass/`, then run the local verification suite (using `-B` so Python does not write `__pycache__` artifacts) from the repository root before committing. In Windows PowerShell, put multiline commands on one line or replace `\` with a backtick (`` ` ``).

```bash
python -B tools/validate_repo.py --fix-mirror
python -B tools/validate_repo.py
python -B tools/release_tools.py version
python -B -m unittest discover -s tests -p 'test_*.py'
python -B tools/release_tools.py stage
python -B tools/release_tools.py verify-release
python -m pip install skills-ref==0.1.1
agentskills validate skills/system-design-compass
npx skills@1.5.26 add . --list
git diff --check
```

| Verification step | What it proves |
|---|---|
| `python -B tools/validate_repo.py --fix-mirror` | Syncs `.agents/skills/system-design-compass/` from `skills/system-design-compass/` with LF line endings. |
| `python -B tools/validate_repo.py` | Required files, entrypoint (`<= 500` words, `<= 300` lines) and reference (`<= 2,500` words) budgets, `17` reference links, `28` workload topics, `2` stdlib scripts, Markdown headings and links, eval JSON syntax, runtime boundaries, and the workspace mirror all pass. |
| `python -B tools/release_tools.py version` | `SKILL.md` `metadata.version` matches `.agents/` mirror, `CHANGELOG.md`, `README.md` badge, `MARKETPLACE_LISTING.md`, and Conventional Commit progression. |
| `python -B -m unittest discover -s tests -p 'test_*.py'` | All `70` unit tests across `tests/` (`test_check_acceptance.py`, `test_compare_evals.py`, `test_evaluate_agy.py`, `test_evaluate_skill.py`, `test_release_tools.py`, `test_skill_scripts.py`, and `test_validate_repo.py`) pass without bytecode caches. |
| `python -B tools/release_tools.py stage` / `verify-release` | Packages deterministic `system-design-compass-v<version>.zip` and verifies `SHA256SUMS.txt` parity with `skills/system-design-compass/`. |
| `agentskills validate skills/system-design-compass` | Frontmatter and directory layout satisfy the `skills-ref==0.1.1` Agent Skills specification. |
| `npx skills@1.5.26 add . --list` | The `system-design-compass` skill is discoverable by the `skills` CLI from a local checkout. |
| `git diff --check` | No trailing whitespace, conflict markers, or formatting corruption were introduced. |

> [!NOTE]
> **CI and Release workflows (`.github/workflows/ci.yml`, `.github/workflows/release.yml`):** `ci.yml` runs on `ubuntu-latest` and `windows-latest` (`Python 3.12`, `Node.js 24`, pinning `SKILLS_REF_VERSION=0.1.1` and `SKILLS_CLI_VERSION=1.5.26`), executing `validate_repo.py`, `release_tools.py version`, all `70` unit tests under `tests/`, `agentskills validate`, `skills ... --list`, the `--agent '*'` installation smoke test, deterministic ZIP staging/verification, and `git diff --exit-code`. `release.yml` discovers unreleased SemVer commits on `main`, re-verifies on both OSes, and publishes immutable GitHub Release archives (`system-design-compass-v<version>.zip` and `SHA256SUMS.txt`).

<details>
<summary><strong>Common validation errors</strong></summary>

- `duplicate heading in <file>`: rename repeated `#` through `######` headings so every heading in a single `.md` file is unique (case-insensitive).
- `broken local link` or `broken markdown anchor`: verify the relative path stays inside the repo root and the `#anchor` matches the target heading after `heading_slug` normalization.
- `workspace mirror out of sync`: run `python -B tools/validate_repo.py --fix-mirror` to copy `skills/system-design-compass/` into `.agents/skills/system-design-compass/` with LF endings.
- `agentskills: command not found`: install the dev-only spec checker with `python -m pip install skills-ref==0.1.1`.

</details>

## Show the behavioral evidence

When modifying [`skills/system-design-compass/SKILL.md`](skills/system-design-compass/SKILL.md) or its [`references/`](skills/system-design-compass/references/), sync the workspace mirror with `python -B tools/validate_repo.py --fix-mirror` and measure the behavioral impact:

1. Add or update a reproducible case in [`evals/benchmark.json`](evals/benchmark.json), [`evals/benchmark-hard.json`](evals/benchmark-hard.json), [`evals/regression.json`](evals/regression.json), or [`evals/trigger-eval.json`](evals/trigger-eval.json) with raw fixtures, critical checks, and unsafe-behavior conditions.
2. Freeze snapshots and follow the [comparative evaluation protocol](evals/README.md), keeping grading rubrics outside subject workspaces.
3. Report behavioral pass rates and context loading proxies separately. Preserve failed, timed-out, and contaminated trials; never relabel missing coverage as a pass.
4. For documentation-only or formatting updates, keep existing skill instructions intact and keep historical evaluation claims scoped to the exact snapshot hashes tested.

## Prepare the pull request

- State the concrete failure mode, documentation gap, or context overhead being fixed.
- Paste the output of `python -B tools/validate_repo.py`, `python -B tools/release_tools.py version`, and the `70` unit tests under `tests/`, along with any evaluation comparison summary if skill instructions changed.
- Remove any edit that cannot be traced directly to the stated problem.
- Report unsafe agent behavior or evaluation-isolation bypasses privately through the [Security policy](SECURITY.md).
