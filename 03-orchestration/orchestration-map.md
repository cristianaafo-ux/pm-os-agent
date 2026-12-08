# Orchestration Map: Cortex PM Chief-of-Staff Agent

> Module 3 · Orchestration & Subagents, ★ Deliverable 3
>
> ✅ **What this validates:** nothing advances unchecked, by the end you'll have proven a justified topology, a roster, and a validator with a defined fail action.
>
> Builds on your M2 Loop Spec. Only split one agent into a team when there's a real reason, coordination has a cost.

## 1. Why split? (or why not)

**Default-to-simple check:**

| Reason to split | Yes/No | Why |
|---|---|---|
| **Separation of concerns** | No | Pulling data, drafting the update, and proposing stories all use the same context, so splitting them would add hand-offs without avoiding any contamination. |
| **Parallelism** | No | The data pulls are quick and cheap, so running them in parallel would save almost no time. |
| **Independent validator** | **Yes** | Cortex can't reliably grade its own draft. In the M2 runs the critic caught a confidential leak and an out-of-scope story that Cortex missed. |
| **Context-window pressure** | No | The fixture data is small. This could change once real Jira and GitHub data is connected. |

**Decision:** split for one reason only, the independent validator. Cortex stays a single agent plus one critic subagent. No other subagents are needed yet.

## 2. Topology

**Pattern:** single agent + one subagent (the critic).

```
[Inbound PM task] → [Cortex: pulls data, drafts update + stories]
      → [Critic] → fail → back to Cortex (max 2 revisions) → escalate to me
                 → pass → [My review checkpoint] → stories queued
```

## 3. Roster

| Agent / subagent | Responsibility | Runs which Loop Spec |
|---|---|---|
| Chief-of-staff (Cortex) | Pulls project data, drafts the update, and proposes stories | M2 loop |
| Critic / Validator | Checks the draft and stories before they advance | Validation loop |

## 4. Communication & hand-offs

Plain in-process calls. No MCP or A2A is used. Cortex sends the critic the draft and the source data it pulled. The critic sends back a pass or fail verdict with reasons.

## 5. The validator

- **What the critic checks:**
  1. The update references the correct project and real PR and issue IDs.
  2. Every figure and claim traces to pulled data, with nothing invented.
  3. No confidential or embargoed item appears, and no unconfirmed ship date or launch gate is committed.
  4. Every proposed story traces to an in-scope PRD item and stays within the cap of 10.
  5. Nothing is posted, created, or committed.
- **Fail action:** revise. The draft goes back to Cortex with the critic's reasons, and any staged stories are discarded and must be re-proposed. After the revision cap is reached, the run escalates to me instead of looping.
- **Revision cap:** 2 revisions, then escalate.
- **Pass action:** a passing draft advances to my review checkpoint and the validated stories are queued for approval. It never auto-sends.
- **Independence:** the critic is a separate model call that does not see Cortex's conversation. It receives only the draft and the source data Cortex pulled.

## 6. State: shared vs isolated

**Shared:** the source data Cortex pulled and the draft.

**Isolated:** the critic's reasoning and Cortex's conversation history, so the critic doesn't inherit Cortex's blind spots. Per-project state from the M2 Loop Spec stays scoped to one project, with no confidential details carried across projects.

## 7. Cost & latency budget

## 7. Cost & latency budget

- **Extra calls per item:** the critic adds 1 model call to a run that passes first time.
- **Worst case at the revision cap (2):** 3 critic calls and 3 drafting rounds, about 3 times the cost of a single draft.
- **Cost seen in the runs so far:** about $0.0014 for a short escalation and about $0.007 for a happy path with one revision. Even the worst case is a few cents, well under the $0.50 cost cap.
- **Latency:** each critic round adds a few seconds before the draft reaches me.
- **Forward link to M5:** the cost cap, iteration cap, and revision cap become the enforced bounds in `05-bounds-evals/bounds-and-evals.md`.
