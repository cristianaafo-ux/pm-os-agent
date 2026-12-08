# Loop Spec: Cortex PM Chief-of-Staff Agent

> Module 2 · Loop Engineering, ★ Deliverable 2
>
> ✅ **What this validates:** the agent knows when to run and when to stop, by the end you'll have proven a one-page Loop Spec with a trigger, a definition of "done," and explicit stop conditions.
>
> Your one-page blueprint for how the work you handed to the agent (M1) actually *runs*.
> An agent is just a prompt that fires itself, this spec says when it fires, what "done" means, and what it needs to do the job. Living document; refine as the course progresses.

## 1. Trigger & loop type

**Chosen type:** Cron + hook.

**Schedule:** Every working day, with the exact time still to be decided. The hook handles on-demand requests during the working day.

**Purpose:** Review project state and backlog, flag risks, and suggest improvements.

**Why this pairing:** I need faster answers when there is a need during my work, as well as a daily review to start the day.

**Alternatives:**
- Cron only is limited to the scheduled time.
- Hook only reduces the agent's autonomy and does not provide a daily review to start the day.
- Heartbeat is not needed because Cortex does not need to check continuously. A working-day review provides proactive coverage, while the hook handles requests between scheduled runs.
- Goal is not the primary loop type because I want Cortex to start at a scheduled time or when requested, rather than continuously pursue an open-ended goal. Each run still needs a clear outcome and stop conditions.

**Idempotency (planned design):**
- For the hook, track message IDs to prevent repeated delivery of the same request from creating duplicate work. A new request can still run even when the project data is unchanged.
- For the daily cron, compare the relevant project state, backlog, and activity with the inputs used for the last completed review of that project. If nothing has changed, record "no changes" rather than create another identical draft.
- Only mark a request or review as completed after it succeeds, so a failed attempt does not prevent a valid retry.

**Why this method:** Message IDs identify repeated requests, while comparing the relevant review inputs detects changes that last-seen activity alone could miss. This keeps the daily review proactive without repeating completed work.

## 2. Goal / definition of done

**A run is done when all of these are true:**

1. Project state, activity, and backlog were retrieved in this run.
2. A draft project update exists, with risks, new backlog tasks, and suggested improvements.
3. Every figure and event in the draft traces to retrieved data.
4. The critic has passed the draft against project data and team norms.
5. Any proposed backlog items were queued only after passing the critic, and each traces to an in-scope PRD item.
6. Anything requiring my attention is listed in its own section.
7. The draft is saved and queued for my approval. Nothing was posted, created, or committed.

For the daily cron, "no changes since the last completed review" also counts as done. It is recorded as "no changes" rather than creating another draft.

**Human control:** I retain approval over changes, escalation, and publication. Cortex never sends. Full above/below-the-line split: see [agent-line-map.md](../01-agent-line/agent-line-map.md).

The stop conditions that end or interrupt a run are in §3.

## 3. Stop conditions

| Condition | What it looks like | What happens |
|---|---|---|
| **Success** | All seven done-criteria in §2 are met: the critic passed the draft, any proposed stories passed the critic before queuing, and the draft is saved and queued for my approval. For the daily cron, "no changes since the last completed review" also counts. | Stop. Mark the run complete, only after it succeeds. Notify me that a draft is waiting. Nothing is posted. |
| **Stuck / give up** | Any of these: project data can't be retrieved after 3 attempts; the critic rejects the draft more than the revision cap (2); the iteration cap (8) or the cost cap is reached; or there is no progress across 2 consecutive iterations. | Stop and log the reason. Keep the last draft marked "held". Don't mark the request as completed, so a valid retry is still possible. Notify me. |
| **Escalate to human** | Any of these: a confidential or embargoed item would appear in the update; a ship or GA date would need committing; a story batch exceeds the cap (10); a proposed story doesn't trace to an in-scope PRD item; an out-of-scope story was already queued (Cortex can't withdraw it); sources conflict or required data is missing. | Stop and hand over to me at the HITL checkpoint (from agent-line-map). I decide what to remove, edit, approve, or escalate. |

## 4. State

**What persists across runs (per project):**
- Roadmap, team norms, and past updates.
- The inputs used for the last completed review, so the daily cron can detect "no changes".
- Processed message IDs, so the hook doesn't repeat the same request.
- The status of each run: completed, held, or escalated.

**What is purged after each run:** the working context. The draft is kept only as a held, unposted file for my review.

**Scope:** state is kept per project. Nothing from one project, especially confidential or embargoed items, carries into another project's update.

## 5. The five things a loop can lean on

_`state` is always-on. `connectors` only if you already have one wired (e.g. a Jira key or Google MCP), otherwise just note it as a plan. `skills`, `subagents`, `work tree` scale with autonomy; "not needed yet, because…" is a valid answer._

| Component | For Cortex |
|---|---|
| **Work tree** (isolated workspace per run, a git worktree) | Not needed yet, because Cortex only writes a held draft file and never changes code or shared data. Revisit if it starts editing shared files. |
| **Skills** (reusable capabilities) | Not needed yet, because there is one workflow and the existing tools cover it. A reusable status-update format could become a skill later. |
| **Plugins / connectors** (tools & access, optional if you don't have one yet) | None wired yet; Cortex reads fixture data. Planned: GitHub and Jira for activity and backlog, read-only at first. |
| **Subagents** (independent check when the loop can't grade itself) | _placeholder → M3 orchestration-map.md_ (the critic already acts as an independent check). |
| **State tracking** | Planned: a per-project record of processed message IDs, last-review inputs, and run status (completed, held, escalated). Not implemented in the build yet. |

> Context plan (M4) and the hand-off to bounds & evals (M5) come in later modules, you'll add them to their own deliverables then, not here.

## Link to live loop

[00-build/agent.py](../00-build/agent.py)
