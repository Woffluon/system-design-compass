# System Design Compass: marketplace listing guide

Field-by-field copy for publishing System Design Compass to an Agent Skills marketplace.

## Overview and field summary

| Step | Form section | Value or action |
|---|---|---|
| Step 1 | Skill ZIP upload | Upload `system-design-compass.zip` (`SKILL.md`, `agents/`, `references/`, `scripts/`). |
| Step 2 | Skill details | Set Name, Summary (160 chars), Full Description, and upload [`assets/system-design-compass-logo.png`](assets/system-design-compass-logo.png). |
| Step 3 | See it in action (demo) | Payment wallet settlement scenario with sample prompt and expected output. |
| Step 4 | Compatibility and pricing | Note Agent Skills specification and zero external dependencies; select `Free (No charge)`. |
| Step 5 | Permissions and setup | Remove auto-filled `apple-music-mcp`, `macOS`, and `uv`. Check `Read Files` (plus `Terminal / Shell` only if running the bundled stdlib scripts); uncheck `Network Access`. |
| Steps 6-8 | Tags, FAQ, and media | Enter 7 tags, 4 FAQs, and upload [`assets/system-design-compass-hero.png`](assets/system-design-compass-hero.png) (`1376x768` PNG) as screenshot. |

## Step 1: Skill package upload

- Field: `Upload your skill ZIP *`
- File to upload: `system-design-compass.zip`
- Contents: the distributable skill package at [`skills/system-design-compass/`](skills/system-design-compass/SKILL.md):
  - `SKILL.md` (`481`-word entrypoint, `94` lines)
  - `agents/openai.yaml` (UI metadata)
  - `references/*.md` (`17` on-demand Markdown guides)
  - `scripts/*.py` (`2` optional stdlib-only Python 3 verification scripts: `capacity_check.py`, `check_deliverable.py`)
- Scope: excludes repository development tools, unit tests, and evaluation logs.

## Step 2: Skill details and identity

### Skill logo asset

- Field: `Skill logo (square, recommended 512×512)`
- File to upload: [`assets/system-design-compass-logo.png`](assets/system-design-compass-logo.png) (vector source: [`assets/system-design-compass-logo.svg`](assets/system-design-compass-logo.svg); see [visual asset specifications](assets/README.md))
- Asset specifications: `512x512` RGBA PNG with transparent background (`22,318` bytes / `22.3 KB`).
- Visual description: `Vector Gate` mark with an Invariant Slate (`#0F172A`) open ring, a 45-degree northeast gate, and a Verification Cobalt (`#2563EB`) asymmetric compass needle with a circular center cutout on a transparent background.

### Skill name field

- Field: `Skill Name *` (max 60 characters)
- Input value:

```text
System Design Compass
```

*(Length: 21 / 60 characters)*

### Summary field

- Field: `Summary *` (up to 300 characters, single line)
- Input value:

```text
AI agent skill for production architecture reviews, scoped ADRs, and zero-downtime migrations. Checks state invariants, failure sequences, and validation tests.
```

*(Length: 160 / 300 characters)*

### Full description field

- Field: `Full Description *` (supports Markdown)
- Input value:

```markdown
Architecture decisions often stall on vague trade-offs or unverified assumptions. Generic advice tells teams to "use a queue" or "add idempotency", while skipping the failure modes that break production systems.

System Design Compass gives your coding agent a workflow to audit architectures, write scoped Architectural Decision Records (ADRs), and plan migrations. It directs the agent to name authoritative state owners, build concrete violating failure sequences, and define testable validation oracles.

### What the skill does

- **Scoped ADR decisions:** Produces concise decisions covering latency, isolation boundaries, retry safety, cost drivers, and measurable reconsideration triggers.
- **Evidence-based architecture reviews:** Audits proposed or existing systems against repository facts, cites exact code evidence, estimates blast radius, and proposes the smallest viable fix.
- **Zero-downtime migration planning:** Defines per-phase sources of truth, dual-write convergence gates, cutover barriers, and rollback boundaries.
- **Production readiness audits:** Evaluates queue backlog recovery capacity, lease fencing, replication lag, and disaster recovery boundaries.
- **System design practice:** Runs structured mock architecture interviews with time-boxed scoping, capacity estimation, and rubric-driven feedback.

### How it works

A compact 481-word entrypoint (`SKILL.md`) routes each request by the unresolved decision:
- **Narrow decisions:** Answered directly within the entrypoint when supplied facts are sufficient.
- **Complex workflows:** Loads only the matching workflow, domain, or boundary sections across 17 reference guides and 28 production workload topics.
- **Zero external dependencies:** Requires no external MCP servers, third-party packages, network calls, or API keys. Bundles 2 optional stdlib-only Python 3 verification scripts (`capacity_check.py`, `check_deliverable.py`). Follows the open Agent Skills specification.

### Engineering checks built into every review

1. **A timeout is an unknown outcome:** Resolve external state before retrying or compensating an ambiguous remote call.
2. **Queue storage is not recovery capacity:** Backlog clearance requires completion capacity above normal arrivals plus retries.
3. **Restoring old binaries does not undo incompatible writes:** Rollback safety depends on mixed-version read and write compatibility.
```

## Step 3: See it in action demo

### Demo request prompt

- Field: `The request (what the buyer types)`
- Input value:

```text
$system-design-compass Review our payment wallet settlement flow. We have an API gateway calling a third-party payment processor, then writing balance updates to Postgres. We are seeing duplicate charge risks during gateway timeouts. Focus on retry identity, atomic ledger updates, and external provider ambiguity.
```

### Demo result output

- Field: `The result (what your agent delivers)`
- Input value:

```markdown
I reviewed the payment wallet settlement flow. The primary risk is duplicate debits caused by ambiguous remote timeouts: when the third-party processor succeeds but the network times out before returning a response, naive retries re-execute the charge under a new request context.

### Architectural Assessment: Payment Wallet Settlement

| Boundary | Invariant | Failure Mode | Enforcement Mechanism |
|---|---|---|---|
| **Retry Identity** | Exactly-once financial effect per client operation | Client retries after network drop and generates fresh request | Scope idempotency key by `tenant_id:account_id:idempotency_key` at the API boundary before calling external services. |
| **Provider Ambiguity** | No local ledger commit without verified external state | 30s timeout on payment capture; outcome unknown | Store payment intent as `PENDING` with deterministic key; query provider reconciliation API before retry or refund. |
| **Ledger Atomicity** | Balance debit and transaction record commit together | DB connection drops after balance deduction | Wrap balance decrement and audit ledger entry in a single serializable database transaction. |
| **Rollback Safety** | Irreversible external charges cannot be rolled back locally | Failed ledger write leaves external capture orphan | Background reconciliation worker polls pending intents, resolves final status, and issues refunds if unlinked. |

### Concrete Violating Failure Sequence
1. Client submits $50 wallet transfer with `idempotency_key: tx_981`.
2. Gateway stores intent `tx_981` as `PENDING` and calls Payment Processor.
3. Payment Processor captures $50 successfully, but response drops due to a transit timeout.
4. Client SDK times out after 10s and retries the request with a newly generated UUID `tx_982`.
5. Gateway treats `tx_982` as a new transaction and captures another $50, causing a double debit.

### Smallest Defensible Correction
1. **Contract-Scoped Idempotency:** Require the client to retain the original business transaction identity across retries. Reject attempts to reuse keys across different payloads.
2. **Intent Reservation:** Commit an `INTENT` record with status `PROCESSING` in Postgres prior to dispatching external network calls.
3. **Reconciliation Gate:** When a remote call times out, do not fail or retry immediately. Transition intent to `IN_DOUBT` and invoke the provider's `GET /v1/charges/{idempotency_key}` status endpoint before deciding whether to retry or reverse.

### Validation Test and Observable Oracle
- **Fault Schedule:** Inject a 15-second dropped connection on the processor HTTP response socket during test runs.
- **Pass/Fail Oracle:** After 5 retry attempts by the client, total external settled volume must equal exactly $50 (1 charge), local ledger must reflect exactly one debit, and zero orphan pending intents remain after the reconciliation worker executes.
```

## Step 4: Compatibility and pricing

### Compatibility note field

- Field: `Compatibility Note`
- Input value:

```text
Compatible with any AI agent supporting the open Agent Skills specification (SKILL.md), including Claude Code, Cursor, Codex CLI, Gemini CLI, VS Code Copilot, and OpenCode. Requires zero external dependencies, no API keys, no network calls, and no MCP servers; includes 2 optional Python 3 stdlib-only verification scripts. (Optional verification scripts and repository development tools require Python 3.10+.)
```

### Pricing model field

- Field: `Pricing Model *`
- Selection: `Free (No charge)`
- Rationale: System Design Compass is MIT-licensed open-source software.

## Step 5: Permissions and tooling

### Required tools and software field

- Field: `Required tools & software`
- Action: Remove any auto-filled entries (such as `apple-music-mcp`, `macOS`, or `uv`). The skill has no external tool or OS requirements.
- Input value:

```text
None
```

*(Leave blank or enter `None`)*

### Tools used checkboxes

- Field: `Tools Used`
- Check:
  - `[x] Read Files` (allows the agent to inspect repository code, schemas, and ADRs when requested).
- Optional:
  - `[ ] Terminal / Shell` (needed only if you want the agent to run the 2 bundled stdlib-only Python 3 verification scripts locally; skill guidance works without shell execution).
- Uncheck:
  - `[ ] Write Files`
  - `[ ] Browser`
  - `[ ] Network Access` (uncheck network access; the skill and its optional local scripts make zero network calls).
  - `[ ] Environment Variables`

### Needs access to and other tool fields

- Field `Needs access to`: leave empty.
- Field `Other tool`: leave blank.

### File scopes field

- Field: `File Scopes`
- Input value:

```text
src/**, docs/**, *.md, *.json, *.yaml
```

*(Or leave empty for project-wide inspection)*

### Permission notes field

- Field: `Notes (optional)`
- Input value:

```text
System Design Compass follows the open Agent Skills specification with 17 on-demand Markdown guides and 2 optional stdlib-only Python 3 verification scripts. It requires zero external packages, zero API keys, no network access, and no background runtime services. The Read Files permission is used solely to inspect repository code, schemas, and configuration when the user requests an architecture review or design recommendation.
```

## Step 6: Tags, categories, and usecases

### Recommended tags

Add these 7 tags:

- `system-design`
- `software-architecture`
- `distributed-systems`
- `adr`
- `reliability`
- `backend`
- `sre`

### Recommended categories

- Primary Category: `Software Architecture`
- Secondary Category: `Engineering Tools` / `Code Review`

### Core usecases

- Production architecture reviews and fault analysis
- Architectural Decision Record (ADR) drafting
- Zero-downtime database and schema migrations
- Queue backlog capacity and recovery audits
- System design mock interview preparation

## Step 7: Extra details and FAQ

### Metadata properties

- Version: `1.2.0`
- Author: `Woffluon`
- License: `MIT`
- Repository URL: `https://github.com/Woffluon/system-design-compass`

### Frequently asked questions

**Q1: Does this skill require any external API keys or MCP servers?**
> A: No. System Design Compass ships 17 Markdown guides and 2 optional Python 3 stdlib-only verification scripts. It has zero external dependencies, makes no external network calls, and requires no third-party API credentials.

**Q2: How does the skill prevent bloating the model context?**
> A: The skill uses a compact 481-word entrypoint (`SKILL.md`) that routes requests by the unresolved decision. Narrow decisions are answered within the entrypoint. The agent loads deeper reference files only when specific boundary guarantees or workload archetypes are unresolved.

**Q3: Which coding agents are supported?**
> A: The skill follows the open Agent Skills specification (`agentskills.io`). It works across Claude Code, Cursor, Codex CLI, Gemini CLI, VS Code Copilot, and any environment that discovers `SKILL.md`.

**Q4: How were the architectural recommendations verified?**
> A: The repository includes a blind comparative evaluation suite (`evals/`). On the frozen `1.1.0` snapshot (`397`-word entrypoint, prior to `1.2.0`), all 8/8 core benchmark cases passed (`40/44` rubric checks, `0` critical violations, `0` unsafe outcomes) under tool-free blind grading on `gemini-3.8-flash-medium`. Full two-model and post-`1.2.0` runs remain open; see [evals/results/2026-10-01.md](evals/results/2026-10-01.md).

## Step 8: Visual media and documentation links

### Recommended screenshots

1. Primary Cover / Banner: [`assets/system-design-compass-hero.png`](assets/system-design-compass-hero.png) (`1376x768` PNG, `1.42 MB`; archived 2026-10-29 physical maquette cover illustration).
2. Square Brand Icon: [`assets/system-design-compass-logo.png`](assets/system-design-compass-logo.png) (`512x512` transparent RGBA PNG, `22.3 KB`; `Vector Gate` mark).

### Documentation link target

- Field: `Documentation Link (Optional)`
- Input value:

```text
https://github.com/Woffluon/system-design-compass#readme
```
