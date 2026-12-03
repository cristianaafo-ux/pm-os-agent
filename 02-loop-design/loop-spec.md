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
- Heartbeat and goal: reasons for ruling these out still to be discussed.

**Idempotency:** Do not create duplicate work when the project state has not changed. Track message IDs and last-seen activity per project. The rationale for this selected method is still to be discussed.

## 2. Goal / definition of done

**Draft proposed success criteria (to refine in Step 2):**

1. Retrieve the latest project information.
2. Identify risks and new backlog tasks.
3. Suggest improvements.
4. Draft a project update.
5. Check the draft against project data and team norms.
6. Highlight anything requiring human attention.

**Human control:** I retain approval over changes, escalation, and publication.

The final definition of done and detectable stop conditions are still to be agreed.

## 3. Stop conditions

| Condition | What it looks like | What happens |
|---|---|---|
| **Success** | _…_ | _…_ |
| **Stuck / give up** | _…_ | _escalate / log / halt_ |
| **Escalate to human** | _…_ | _HITL checkpoint (from agent-line-map)_ |

## 4. State

_What persists across iterations, and what's the scope? (e.g. per-project context and last week's update; no cross-project confidential leakage.)_

## 5. The five things a loop can lean on

_`state` is always-on. `connectors` only if you already have one wired (e.g. a Jira key or Google MCP), otherwise just note it as a plan. `skills`, `subagents`, `work tree` scale with autonomy; "not needed yet, because…" is a valid answer._

| Component | For Cortex |
|---|---|
| **Work tree** (isolated workspace per run, a git worktree) | _…_ |
| **Skills** (reusable capabilities) | _…_ |
| **Plugins / connectors** (tools & access, optional if you don't have one yet) | _…_ |
| **Subagents** (independent check when the loop can't grade itself) | _placeholder → M3 orchestration-map.md_ |
| **State tracking** | _…_ |

> Context plan (M4) and the hand-off to bounds & evals (M5) come in later modules, you'll add them to their own deliverables then, not here.

## Link to live loop

_[path to your agent in `00-build/`]_
