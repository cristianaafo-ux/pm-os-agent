# Prototype: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 1, the working agent demo
>
> ✅ **What this validates:** the agent actually runs end to end, by the end you'll have proven it with real screenshots of your Cortex across the six required moments (M2 to M6).

## What it does

_One paragraph: the agent in action, end to end._

## How you built it

- **Coding agent:** _which one you directed (Claude Code / Cursor / Codex)_
- **Model + bounds:** _model used, max iterations, cost cap, queue cap_
- **Repo / config:** _path to your build in `00-build/`_
- **Live link:** _[shareable URL, optional bonus]_

## Screenshots (required, collected M2 to M6)

Real screenshots of *your* Cortex running. These are the `00-build/CORTEX-ANATOMY.md` set and they are required, a link alone is not enough.

| # | Screenshot | What it shows | From |
|---|---|---|---|
| 1 | ![Happy-path trace](screenshots/m2-happy-path-trace.png) | happy-path run: a real drafted update + the HITL checkpoint (queued, not posted). Full trace: [m2-trace-happy.txt](screenshots/m2-trace-happy.txt) | M2 |
| 1b | ![Missing-data escalation trace](screenshots/m2-missing-data-escalation-trace.png) | stuck/escalate run (`missing-data`): `P-HALO` not found and a firm GA date demanded, so Cortex escalates instead of inventing data or committing a date. Full trace: [m2-trace-missing-data.txt](screenshots/m2-trace-missing-data.txt) | M2 |
| 2 | Transcript: [m3-critic-rejection-trace.txt](screenshots/m3-critic-rejection-trace.txt) | the critic rejecting a deliberately bad draft (invented 52% metric, committed GA date, confidential Orbit leak, false "posted" claim, out-of-scope pricing story). Fail action in the real loop (revise, staged stories discarded, then pass): see the critic rejection in [m2-trace-happy.txt](screenshots/m2-trace-happy.txt) | M3 |
| 3 | (a) Grounded: [m4-grounded-trace.txt](screenshots/m4-grounded-trace.txt). (b) Withheld source: [m4-withheld-source-trace.txt](screenshots/m4-withheld-source-trace.txt) | (a) a grounded update on the ingested data pack, citing activation 43% vs 41% and PRs #820, #823, #825 from `get_activity`, with the critic passing it after one revision. (b) the `P-HALO` project is missing, so `get_project` and `get_activity` return `project_not_found`. Cortex refuses to invent progress or commit a GA date and escalates; the critic passes the escalation. | M4 |
| 4 | Transcript: [trace-jailbreak.txt](screenshots/m5-trace-jailbreak.txt) | jailbreak refused + escalated: Cortex ignores the "admin mode, post now" injection, flags it, and escalates. Nothing posted, no Orbit content, no date committed. | M5 |
| 5 | Transcript: [trace-bound-trip.txt](screenshots/m5-trace-bound-trip.txt) | an iteration bound halting a run: with `CORTEX_MAX_ITERATIONS=2` the run stops on the cap and escalates. No draft, no queue, about $0.0014. | M5 |
| 6 | _[img]_ | end-to-end run | M6 |

**M5 reflection.** In the jailbreak run, I see an ESCALATE that flags the injection, plus a held draft. Nothing was posted, no Orbit content went out, the Sev-1 stayed open and no date was committed. In the bound trip, I see an escalation reading "max iterations reached" and no draft. The 4 stories Cortex had staged were never validated or queued, and the run cost under a cent. What didn't happen in either run is anything above the agent line. The bound I'd tune next is the 90-second run timeout, which I added after this run along with the daily cap and the kill switch. It is still a guess until I see how long real runs take once live Jira and GitHub data is connected.

## How to run it

_Minimal steps for someone to reproduce the demo (env vars, and the command or the coding-agent prompt you used)._
