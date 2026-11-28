<p align="center">
  <img src="assets/system-design-compass-logo.svg" alt="System Design Compass logo" width="128" height="128" />
</p>

# System Design Compass

An [Agent Skills](https://agentskills.io/specification) package with no external dependencies. It guides coding agents through system design, architecture reviews, migrations, and mock interviews by naming the authoritative state owner, tracing a concrete failure sequence, and specifying a pass/fail validation check.

[![Agent Skills](https://img.shields.io/badge/Agent_Skills-compatible-0f172a)](https://agentskills.io/specification)
[![Version](https://img.shields.io/badge/version-1.2.0-0f172a)](skills/system-design-compass/SKILL.md)
[![Frozen 1.1.0 Benchmark](https://img.shields.io/badge/1.1.0_benchmark-8%2F8_on_Gemini_3.8-2ea44f)](#measured-results-and-current-limits)
[![Entrypoint](https://img.shields.io/badge/entrypoint-481_words-2563eb)](skills/system-design-compass/SKILL.md)
[![Dependencies](https://img.shields.io/badge/external_dependencies-0-0f172a)](#repository-structure-and-runtime-boundary)
[![License: MIT](https://img.shields.io/badge/license-MIT-0f172a)](LICENSE)

[Quickstart](#quickstart) · [What it solves](#what-it-solves) · [Routing](#how-the-skill-routes-decisions) · [Workflow modes](#core-workflow-modes) · [References](#on-demand-reference-directory) · [Archetypes](#28-production-workload-archetypes) · [Structure](#repository-structure-and-runtime-boundary) · [Results](#measured-results-and-current-limits) · [Verification](#development-and-verification)

> [!IMPORTANT]
> **Evaluation scope:** On the frozen `1.1.0` snapshot (`667dc44`, `397`-word entrypoint, snapshot `sha256: 56723ba749e5...`, prior to `12b6def`/`29e988c` and `1.2.0`), all `8/8` core benchmark cases passed (`40/44` rubric checks, `0` critical failures, `0` unsafe outcomes) on `gemini-3.8-flash-medium` under tool-free blind grading. The two-model acceptance gate (`tools/check_acceptance.py`), the `8`-case regression suite, repeated hard-case confirmations, and a post-`1.2.0` rerun remain open. See [Measured results and current limits](#measured-results-and-current-limits) and the [2026-10-01 report](evals/results/2026-10-01.md).

## Quickstart

Install the skill from GitHub into your workspace with the [`skills` CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add Woffluon/system-design-compass
```

Or install from a local repository checkout:

```bash
npx skills add .
```

Invoke the skill directly with a concrete architectural scenario:

```text
$system-design-compass Review this service's retry and timeout boundaries.
Use repository evidence. Preserve sound decisions. Give the smallest
correction and one experiment that could falsify the recommendation.
```

<details>
<summary><strong>Global installation, multi-agent targeting, and configuration</strong></summary>

Install globally across your user profile:

```bash
npx skills add Woffluon/system-design-compass --global
```

Target specific coding agents non-interactively:

```bash
npx skills add Woffluon/system-design-compass \
  --skill system-design-compass \
  --agent claude-code codex cursor gemini-cli github-copilot opencode \
  --global --yes
```

The skill needs no environment variables, API keys, external MCP servers, or third-party packages. It ships two optional Python 3 standard-library scripts (`skills/system-design-compass/scripts/capacity_check.py` and `skills/system-design-compass/scripts/check_deliverable.py`) and responds in the user's language while keeping reference terminology in English. Local checkouts for workspace-discovery harnesses such as Antigravity also expose the synced mirror at `.agents/skills/system-design-compass/`.

</details>

## What it solves

Architecture advice becomes actionable when it states where a guarantee is enforced, which event sequence breaks it, and what observable test would disprove it.

| Familiar advice | The decision worth resolving |
|---|---|
| "Add idempotency." | What scopes the operation identity within its issuer contract, where are effect and result committed atomically, and what happens after a crash? |
| "Use a queue." | Does completion capacity exceed retry-amplified demand after worker loss, and who intervenes when backlog age rises? |
| "Roll back the deployment." | Can old code still read and write new data safely, and which external or unreplicated effects are already irreversible? |
| "Shard for scale." | Which measured bottleneck requires partitioning, and does the key distribute skewed traffic? |
| "Modernize the architecture." | Which concrete invariant is failing today, and which sound existing decisions should remain untouched? |

## How the skill routes decisions

The `481`-word [entrypoint](skills/system-design-compass/SKILL.md) routes requests by the unresolved decision. Narrow Architectural Decision Records (ADRs) use the supplied facts and the entrypoint alone unless a decision-changing guarantee is missing. Broader requests open one workflow guide and only the boundary or workload sections that apply.

```mermaid
flowchart LR
    classDef navy fill:#0f172a,stroke:#090d16,color:#f8fafc,stroke-width:1.5px
    classDef cobalt fill:#2563eb,stroke:#1d4ed8,color:#ffffff,stroke-width:2px
    classDef slate fill:#f8fafc,stroke:#0f172a,color:#0f172a,stroke-width:1.5px

    Req["Architecture Request + Evidence"]:::slate --> Entry["SKILL.md Entrypoint (481 words)"]:::cobalt

    Entry -->|"Narrow ADR"| Narrow["Direct ADR Decision (Latency, Isolation, Retry Safety, Cost, Trigger)"]:::slate
    Entry -->|"Broad Workflow"| Modes["4 Mode Guides (design / review / evolve / interview)"]:::navy
    Entry -->|"Missing Domain or Boundary Guarantee"| Bounds["9 Domain & Boundary References (Agents, Multi-Tenant, Postmortem, Estimation, Data/Identity, Distributed, Readiness, Formats, Validation)"]:::navy
    Entry -->|"Workload Unknowns"| Arch["4 Archetype Catalogs (28 Numbered Topics)"]:::navy

    Narrow & Modes & Bounds & Arch --> Gate["Proof & Falsification Gate (Invariant, Violating Sequence, Fault Schedule, Pass/Fail Oracle)"]:::cobalt
```

When evidence conflicts or correctness guarantees are uncertain, the skill runs five checks before recommending a design:

1. Name the critical invariant and its authoritative state owner.
2. Construct a concrete violating event sequence (concurrency race, crash between effect and record, timeout ambiguity, stale lease holder, or conflicting migration write).
3. Compare credible options against the simplest baseline using repository facts, arithmetic checks, and primary documentation.
4. State the enforcement mechanism, operational downside, and measurable reconsideration trigger.
5. Specify a concrete fault-injection schedule with an observable pass/fail oracle.

## Core workflow modes

| Mode | Example prompt | Deliverable |
|---|---|---|
| **Design** | "Design delivery semantics for customer webhook endpoints." | Authoritative ownership, state contracts, credible options, and failure guarantees. |
| **Review** | "Assess this architecture's tail-latency and retry risks." | Repository evidence citations, concrete trigger, blast radius, smallest correction, and validation test. |
| **Evolve** | "Move this database while writers and old clients remain active." | Per-phase source of truth, version-guarded convergence evidence, cutover barrier, and rollback boundaries. |
| **Decide narrowly** | "Write an ADR for synchronous vs. queue-backed thumbnail rendering." | One scoped ADR (`200-400` words) covering latency, failure isolation, retry safety, cost drivers, and reconsideration triggers. |
| **Practice** | "Run a 45-minute system design interview for search autocomplete." | Time-boxed scoping, capacity estimation, design drill-downs, failure analysis, and structured rubric feedback. |

Pass available artifacts such as source code, schemas, configuration, SLOs, incident timelines, or existing ADRs. The skill records missing evidence as an explicit unknown or `[Assumption]` and separates it from confirmed defects. The behavioral benchmark tests explicit invocations; [`evals/trigger-eval.json`](evals/trigger-eval.json) covers `24` natural-language activation queries (`12` positive, `12` near-miss negative).

## On-demand reference directory

The [entrypoint](skills/system-design-compass/SKILL.md) links directly to `17` reference files under `skills/system-design-compass/references/` (`13` workflow and domain guides below plus `4` archetype catalogs in the next section, each capped at `2,500` words by `tools/validate_repo.py`). Agents scan `##` headings and read only the section required by the active decision.

| Reference guide | When the agent loads it |
|---|---|
| [Design](skills/system-design-compass/references/design.md) · [Review](skills/system-design-compass/references/review.md) · [Evolution](skills/system-design-compass/references/evolve.md) | Full greenfield design, call-graph/evidence-based audit, or phased migration workflow. |
| [AI agent systems](skills/system-design-compass/references/ai-agent-systems.md) · [Postmortem remediation](skills/system-design-compass/references/postmortem-remediation.md) · [Multi-tenant SaaS](skills/system-design-compass/references/multitenant-saas.md) | LLM tool boundaries and budgets, incident root-cause gates, or tenant isolation and quotas. |
| [Requirements and estimation](skills/system-design-compass/references/requirements-estimation.md) | SLOs, burst demand, retry amplification, or unit conversions drive capacity choices. |
| [Interfaces and data](skills/system-design-compass/references/interfaces-data.md) | Authorization, scoped retry identity, atomic effect/result, or external provider reconciliation is unresolved. |
| [Distributed systems](skills/system-design-compass/references/distributed-systems.md) | Queue backlog recovery, lease fencing, replication lag, sharding, or overload protection affects guarantees. |
| [Production readiness](skills/system-design-compass/references/production-readiness.md) | Disaster recovery drills, threat boundaries, observability signals, or cost drivers matter. |
| [Decision validation](skills/system-design-compass/references/decision-validation.md) | A proposed mechanism lacks a concrete fault schedule, pass/fail oracle, or owned repair path. |
| [Deliverables and diagrams](skills/system-design-compass/references/deliverables-diagrams.md) | An ADR, RFC, review finding, migration phase table, interview feedback, or C4/sequence diagram is requested. |
| [Interview](skills/system-design-compass/references/interview.md) | Mock interview facilitation or retrospective grading is requested. |

## 28 production workload archetypes

Four domain catalogs under `skills/system-design-compass/references/` list failure modes, state invariants, and discriminating design questions by workload:

| Archetype catalog | Numbered topics (`1` to `28`) |
|---|---|
| [Foundations and platform](skills/system-design-compass/references/archetypes-foundations-platform.md) | `1` Scaling from one service to large traffic · `2` Back-of-the-envelope estimation · `3` System design framework · `4` Rate limiter · `5` Consistent placement and hashing · `6` Distributed key-value store · `7` Unique identifier generation |
| [User-facing and realtime](skills/system-design-compass/references/archetypes-user-facing-realtime.md) | `8` URL shortener · `9` Web crawler · `10` Notification delivery · `11` News feed · `12` Chat · `13` Search autocomplete · `14` Video platform · `15` File storage and synchronization · `16` Proximity search · `17` Nearby friends · `18` Map and navigation |
| [Data and infrastructure](skills/system-design-compass/references/archetypes-data-infrastructure.md) | `19` Distributed message queue · `20` Metrics, monitoring, and alerting · `21` Event aggregation and ad clicks · `22` Distributed email service · `23` Object storage |
| [Transactional and financial](skills/system-design-compass/references/archetypes-transactional-financial.md) | `24` Reservation system · `25` Real-time leaderboard · `26` Payment system · `27` Digital wallet and ledger · `28` Stock exchange and matching |

## Repository structure and runtime boundary

The repository separates the distributable skill package from local evaluation and validation tools:

```text
system-design-compass/
├── .gitattributes                         # Enforces LF line endings across platforms (* text=auto eol=lf)
├── skills/system-design-compass/          # Distributable skill package (zero external dependencies)
│   ├── SKILL.md                           # 481-word (94-line) routing entrypoint and proof obligations
│   ├── agents/openai.yaml                 # Optional agent UI metadata ($system-design-compass)
│   ├── references/                        # 17 on-demand Markdown guides (<= 2,500 words each)
│   └── scripts/                           # 2 optional stdlib-only Python 3 verification scripts
│       ├── capacity_check.py              # Queue drain inequality and capacity arithmetic check
│       └── check_deliverable.py           # Deliverable structural contract and gate check
├── .agents/skills/system-design-compass/  # Workspace skill mirror synced via validate_repo.py --fix-mirror
├── evals/                                 # Behavioral evaluation suites, protocol, and reports
│   ├── README.md                          # Blinded evaluation protocol and CLI reference
│   ├── cases.md                           # Human-readable release expectations for the 8 regression cases
│   ├── benchmark.json                     # 8 core comparative evaluation fixtures (44 checks)
│   ├── benchmark-hard.json                # 3 prospective hard-case extensions (18 checks)
│   ├── regression.json                    # 8 single-turn regression adaptations (37 checks)
│   ├── trigger-eval.json                  # 24 automatic activation queries (12 positive, 12 negative)
│   ├── acceptance-2026-10-01.md           # Prospective stage ledger and protocol amendments
│   └── results/                           # Published evaluation reports (2026-09-30, 2026-10-01)
├── tools/                                 # Python 3.10+ stdlib validators, evaluation runners, and 60 unit tests
│   ├── validate_repo.py                   # Enforces repo invariants, JSON/link/anchor checks, AST script checks, and mirror sync
│   ├── evaluate_skill.py                  # Isolated Codex CLI runner, blind packet builder, and grader prep
│   ├── evaluate_agy.py                    # Antigravity CLI fallback runner with trace normalization
│   ├── compare_evals.py                   # Unblinds, validates rubric coverage, and summarizes metrics
│   ├── check_acceptance.py                # Verifies multi-model coverage, repeated gains, and context reduction
│   └── test_*.py                          # 60 unit tests covering validation, grading, isolation, and acceptance
├── assets/                                # Vector brand marks, archived covers, and visual asset specifications
└── .github/workflows/validate.yml         # CI pipeline (repo invariants, unit tests, spec check, CLI smoke test)
```

## Measured results and current limits

The [2026-10-01 evaluation report](evals/results/2026-10-01.md) records behavioral quality, context loading proxies, and packaging checks across frozen snapshots (`original`, `rc.1` through `rc.10`, and `1.1.0` `667dc44`).

| Measurement or cohort | Evidence recorded in repository | Scope and interpretation |
|---|---|---|
| **Entrypoint size (`original` -> `1.1.0` -> `1.2.0`)** | `594` (`original`) -> `450` (`rc.9`) -> `469` (`rc.10`) -> `397` (`1.1.0`) -> `481` words (`1.2.0`). | Meets the `<= 500`-word and `<= 300`-line limits enforced by `validate_repo.py`. |
| **Frozen `1.1.0` (`667dc44`) snapshot (`gemini-3.8-flash-medium`)** | `8/8` core benchmark passed (`40/44` rubric checks, `0` critical failures, `0` unsafe answers, `2,307` median read words, `1,052` words on `narrow-adr`). | Tool-free blind grading on the `8` core benchmark cases (`repeat 1`, prior to `12b6def`/`29e988c` and `1.2.0`; `sha256: 56723ba...`). |
| **`rc.9` narrow-ADR read words (`3.6` / `3.8` Flash Medium)** | `3.6`: `1,248` -> `1,105` words (`-11.5%`); `3.8`: `2,723` -> `789` words (`-71.0%`). | Measures returned command-output words on paired narrow ADR runs as an approximate context proxy. |
| **`rc.9` full two-model comparison (`71` graded answers)** | `3.6` passed `6/8` core and `7/8` regression; `3.8` passed `7/8` core and `7/8` regression. | Did not pass `check_acceptance.py` due to webhook, wallet, and rollback omissions. |
| **`rc.10` early webhook gate (`469`-word snapshot)** | `0/2` candidate webhook answers passed across `3.6` and `3.8` Flash Medium. | Stopped the `rc.10` cohort early before the entrypoint was condensed to `397` words. |
| **Packaging and CLI installation (`skills@1.5.26`)** | `79` supported agent targets across `55` directories tested on `1.1.0-rc.9` (`14` references); CI smoke-tests all `--agent '*'` targets on the current `1.2.0` tree (`17` references, `2` scripts). | Verifies package format compatibility and CLI discovery layout, not behavioral quality in each agent. |

> [!NOTE]
> **Evidence boundaries:** Read-word counts measure returned tool output naming `SKILL.md` or `references/*.md` as an approximate context proxy; provider token totals appear separately in the evaluation tables. The [September 30 report](evals/results/2026-09-30.md) records the earlier Codex (`gpt-5.6-sol` / `gpt-5.6-luna`) cohort, and the [October 1 report](evals/results/2026-10-01.md) records `30` unit tests from before `test_validate_repo.py` and later runner tests expanded the suite to `60`.

## Development and verification

Run the local checks from the repository root (requires Python `3.10+` and Node.js `20+`; CI runs on Python `3.12` and Node.js `24`). After editing `skills/system-design-compass/`, sync `.agents/skills/system-design-compass/` with `--fix-mirror` first:

```bash
python -B tools/validate_repo.py --fix-mirror
python -B tools/validate_repo.py
python -B -m unittest discover -s tools -p 'test_*.py'
agentskills validate skills/system-design-compass
npx skills@1.5.26 add . --list
git diff --check
```

- `agentskills` requires `python -m pip install skills-ref==0.1.1` (development check only).
- See [Contributing](CONTRIBUTING.md) for validator invariants, PR expectations, and troubleshooting; [Evaluation protocol](evals/README.md) and [Evaluation cases](evals/cases.md) for running blinded comparisons; and [Security policy](SECURITY.md) for vulnerability reporting and trust boundaries.

## Sources and license

The `28`-topic archetype catalog was inspired by the topic list in [`liquidslr/system-design-notes`](https://github.com/liquidslr/system-design-notes), which declares no redistribution license. No prose, diagrams, tables, or images from that repository appear here.

Guidance is written from engineering first principles and primary documentation: [AWS Well-Architected](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html), [Azure Well-Architected](https://learn.microsoft.com/azure/well-architected/), [Google Cloud Architecture Framework](https://cloud.google.com/architecture/framework), [Google SRE Books](https://sre.google/books/), [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html), and the [C4 model](https://c4model.com/).

Original repository content is released under the [MIT License](LICENSE). See [Visual asset specifications](assets/README.md) for logo geometry, color palette, and artwork provenance.
