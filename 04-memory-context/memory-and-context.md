# Context Engineering & Memory: Cortex PM Chief-of-Staff Agent

> Module 4 · Context Engineering & Memory
>
> ✅ **What this validates:** the agent reasons on the right, safe inputs, by the end you'll have proven a context budget, per-source retrieve-vs-long-context decisions, and a memory map with risk mitigations.
>
> 🗂️ **How the lab maps to this file:** In **Part A** (before the lecture) you don't edit this file, you rough-draft on scratch, focused on the per-source calls in **section 2** plus a quick remember/forget + "how it rots" sketch. In **Part B** (after the lecture) you complete **all five sections**; the Lab Guide's guided builder writes this file for you to copy in and commit.

## 1. Context budget

Each loop iteration receives, in priority order:
1. The task brief (what is being asked).
2. Team norms (the rules that always apply).
3. Project status and activity (the evidence for the update).
4. The roadmap slice for the project.
5. Past updates (format and precedent). These are the first to drop if space runs out.

## 2. Retrieve vs. long-context: per source

For each data source, decide: **retrieve** (narrow a large/changing corpus to the relevant slice) or **long-context** (just include a bounded set you can reason over).

| Source | Size / volatility | Decision | Deciding factor | Why |
|---|---|---|---|---|
| GitHub/Jira activity (`get_activity`) | Large, changes every week | Retrieve | Volatility | It changes constantly and grows. Every claim in the update must trace to the exact PR or issue, so Cortex pulls it fresh each run. |
| Past updates (`search_past_updates`) | Unbounded, grows | Retrieve | Size | It grows without limit. Cortex only needs the few updates that match, for format and precedent. |
| Roadmap (`get_roadmap`) | Medium, slow-changing, has confidential items | Retrieve (relevant slice) | Citation/audit | Pulling only the relevant project's slice keeps confidential items out of what Cortex sees. The build still returns the whole file today, so the slice is the design, not yet the code. |
| Team norms (`get_norms`) | Medium, must stay current | Long-context | Size | It is small and every rule matters, so the whole playbook is read each run. It is pulled fresh, so it stays current. |
| This week's task brief (`get_task`) | Bounded, static | Long-context | Size | It is one static document and Cortex needs all of it. |

## 3. Retrieval quality plan

Each retrieved source gets the agentic moves its failure mode demands. This is what separates modern agentic retrieval from naive "embed → top-k → stuff". Not every move applies everywhere.

| Source | Routing | Document grading | Reranking | Self-verification | Caching | Failure mode it covers |
|---|---|---|---|---|---|---|
| `get_activity` | | | | ✓ | | An invented or mismatched metric. Check that each claim in the update traces to a pulled PR, issue, or figure. The critic already does a version of this. |
| `search_past_updates` | | ✓ | ✓ | | | Crude keyword matching returns unrelated items (it did for the `P-HALO` run). Grade what comes back, and put the best matches first. |
| `get_roadmap` | ✓ | ✓ | | | | A confidential item leaking into the update. Query only the relevant project's slice, then check that the slice contains nothing confidential. |

**Not used, and why:**
- **Caching:** not needed yet. The data is small and changes every week, so a cached result would go stale.
- **Reranking on activity and roadmap:** the result sets are small, so ordering adds little.

**Where the build stands:** self-verification on activity exists in the critic. The `get_roadmap` slicing and the grading of past updates are the design, not yet the code. A deterministic confidential-name check on the draft was added in M4 Step 0 as a backstop.

## 4. Memory map (your PM brain)

| Memory type | What Cortex stores | Scope / TTL |
|---|---|---|
| **Working** (in-loop) | The task, pulled data, drafts, and critic verdicts | This run only. Discarded afterwards, except the held draft file for my review. |
| **Episodic** (past runs) | Past status updates, the decision log, the last review's inputs (for the daily "no changes" check), and processed message IDs | Per project. About 90 days, so it doesn't go stale. |
| **Semantic** (durable facts/prefs) | Team norms and roadmap facts that are safe to share | Refreshed each time the data is ingested. Reviewed monthly. |
| **Shared** (across agents) | The source data and the draft that the critic also sees | One run only. The critic's reasoning stays isolated (see the orchestration map). |

Read and write scope follows the M1 agent line: Cortex reads these stores and writes only held drafts and queued proposals. It never writes to the roadmap or norms.

## 5. Memory risks & mitigations

| Risk | Where it bites Cortex | Mitigation |
|---|---|---|
| **Drift** | Old updates slowly change the format and tone Cortex copies. | Check against the current team norms, not just the last update. |
| **Poisoning** | A task brief or pasted notes with embedded instructions get trusted. | Treat brief and pasted content as data, not instructions. Keep the injection refusal and the critic. |
| **Staleness** | An old roadmap or norm gets cited as current. | Pull fresh each run, and put a time limit on stored items (the 90-day TTL above). |
| **Confidential / retention** | Embargoed roadmap items (Orbit, Pulsar) or personal data get stored or leaked. | Scope memory per project. Never store embargoed items in episodic or shared memory. Delete on a schedule. The critic's deterministic confidential-name check is the backstop. |

TTLs become enforced bounds in M5 (`05-bounds-evals/bounds-and-evals.md`).
