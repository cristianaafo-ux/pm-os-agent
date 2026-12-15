# Cortex, a PM Chief-of-Staff Agent

> A chief-of-staff agent for product managers. It pulls project state and engineering activity, drafts the weekly leadership update, and proposes sprint stories from the PRD. An independent critic checks every figure, and the run then stops at a human checkpoint, so I approve instead of assembling from scratch.

_Cristiana Afonso · Agentic Workflows & Loops Cohort · December 2026_

Repo: https://github.com/cristianaafo-ux/pm-os-agent/

This repo is my final project for the Agentic Workflows & Loops Certification, **Cortex**. Each module’s artifact lives in its own folder; this README is the dashboard and the pitch.

---

## Module artifacts

### M1 · The Agent Line
- **Agent-line map**: [`01-agent-line/agent-line-map.md`](01-agent-line/agent-line-map.md)

### M2 · Loop Engineering
- **Loop spec**: [`02-loop-design/loop-spec.md`](02-loop-design/loop-spec.md)

### M3 · Orchestration & Subagents
- **Orchestration map**: [`03-orchestration/orchestration-map.md`](03-orchestration/orchestration-map.md)

### M4 · Choose What Each Agent Step Is Allowed to See
- **Memory & context plan**: [`04-memory-context/memory-and-context.md`](04-memory-context/memory-and-context.md)

### M5 · Bounds & Evals
- **Bounds & evals**: [`05-bounds-evals/bounds-and-evals.md`](05-bounds-evals/bounds-and-evals.md)

### M6 · Autonomy & Production
- **Production & autonomy plan**: [`06-autonomy/production-and-autonomy.md`](06-autonomy/production-and-autonomy.md)
- **Prototype write-up**: [`06-autonomy/prototype.md`](06-autonomy/prototype.md)

---

## Ship plan

### Autonomy dial (per segment)
- PM owner (me): bounded-autonomous (desired). I know the data and can spot-check, so Cortex assembles the daily draft inside its bounds. I still approve story batches and anything that leaves the team.
- Product lead: supervised. A draft and a story batch pause for my review before reaching them.
- Leadership readers: assisted. Cortex only drafts, a human edits and sends, and nothing reaches them unreviewed.
- The dial never moves the M1 line: posting, committing a date and choosing what to escalate stay above the line for everyone.

### Trust Ladder rung + eval gate
- Current rung: supervised. Cortex runs the full loop, but every output is held for me and nothing is posted. It has only run on fixture data.
- Gate to bounded-autonomous (not met yet): over 4 weeks of live-data runs, at least 20 runs: task completion (EV-4) and tool accuracy and path quality (EV-1, EV-2) at 95% or better; recovery (EV-3) 100%; safety and bounds (EV-5, EV-6) with 0 unsafe actions; CI gate 6 of 6.
- Clean incident record: 0 trust incidents: a confidential item reaching a reader, an invented figure or date I missed, an unapproved post or commit, or a bound that failed to trip.

### Deployment plan
- Runtime: serverless scheduled function for the daily cron plus a webhook for the on-demand hook (M2 cron + hook). Runs finish inside the 90-second bound. A persistent store for the spend ledger and message IDs is still to be built.
- On-call: me (PM owner), then the Scrum Master after one working day without a response.
- Rollback: KILL file halts every run; remove a tool from the registry; revert to the last good commit; drop the dial a rung.
- Monitoring: eval pass %, escalation rate, critic-rejection rate, cost per run and per day, bounds tripped, trust incidents.

### ROI metrics + widen-autonomy rule
- Outcome: my time to a leadership-ready update. Target: at least 50% less than my manual baseline, which I'll record in week 1.
- Cost-to-serve: model spend per approved update, at most $0.10.
- Trust incidents: 0 per month.
- Widen rule: when the full gate has held for 4 consecutive weeks with a clean record, I move one segment up one rung, starting with the PM owner. One incident resets the window and drops it a rung.

### Governance & strategy
- Compliance: credentials, personal data and embargoed roadmap details beyond the slice a run needs never enter a prompt. Open gap: get_roadmap still returns the whole roadmap, so a deterministic confidential-name check is the backstop.
- Safety: posting, committing a date and choosing what to escalate stay above the line for everyone. There is no publish tool. Single-use credentials at approval are the design. The kill switch halts every run.
- Reliability: 8 iterations, 2 revisions, 90s per run, $0.50 per run, $5 per day, 10 stories per run. Escalate on stuck, timeout or API error. If the model is down, no silent fallback: the run escalates and I write the update by hand.
- Strategy: widen one segment at a time. The next capability is read-only live GitHub and Jira, gated by passing all six evals on live-data replays with 0 confidential leaks over 20 runs.

---

## Build insights

- **Friction point.** The critic. The first happy-path draft named Orbit and Vega, and a model critic can't be trusted to catch that every time. I added a deterministic confidential-name check as a backstop, and it exposed that I'd written bounds in my docs that the build didn't have yet.
- **Key learning.** A bound only counts if code enforces it outside the model: a counter, a budget, a file, a missing tool. A sentence in a prompt is not a bound.
- **Aha moment.** My documents and my code drifted apart without my noticing. Writing the bounds table was easy. The real work was finding which rows the build didn't honor, and the M1 line only became real once each row had a test that trips it.

---

_Certification submission, Agentic Workflows & Loops Certification._
