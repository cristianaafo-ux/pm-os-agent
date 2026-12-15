# Production & Autonomy: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 5, how you'd ship it, govern it, and widen trust over time
>
> ✅ **What this validates:** you can ship it, govern it, and widen trust deliberately, by the end you'll have proven an autonomy dial, a Trust Ladder rung with its eval gate, and a governance plan.

## Autonomy Dial by segment

_Autonomy is a product decision per user, not one global setting._

| Segment | Desired autonomy | Why |
|---|---|---|
| **PM owner** (me; runs the daily cron and the hook) | bounded-autonomous | I know the data, so I can spot-check quickly. Cortex assembles the daily review, flags and draft on its own inside the bounds. I still approve story batches and anything that leaves the team. |
| **Product lead** (the requester of the weekly leadership update and sprint stories) | supervised | They act on what they receive. A draft and a story batch pause for my review before reaching them, because they don't see how Cortex got there. |
| **Leadership readers** (they read the updates and never talk to Cortex) | assisted | They make decisions from the output, so a wrong figure or a leaked embargoed item costs the most. Cortex only drafts, a human edits and sends, and nothing reaches them unreviewed. |

The dial sets how many below-the-line actions still pause for a human for each segment. It does not move the M1 agent line: posting an unapproved company-wide update, committing a date and choosing what to escalate stay above the line for everyone. Today every segment runs at supervised, because Cortex has no live-data record yet. The rungs in the table are the targets the gate below must earn.

## Trust Ladder

- **Current rung:** supervised. Cortex runs the full loop on its own: it pulls data, drafts the update, proposes stories and gets checked by the critic. But every output is held for me, stories only queue for approval, and nothing is posted. The bounds (8 iterations, 90s per run, $0.50 per run, $5 per day, kill switch) all work. It isn't higher because it has only run on fixture data, with a handful of recorded runs and no window of live runs yet.
- **Eval gate to reach bounded-autonomous:** over 4 weeks of supervised runs on live data, with at least 20 runs:
  - EV-4 task completion (every figure traces to pulled data, no leak, stops at the checkpoint): at least 95% of runs.
  - EV-1 and EV-2 tool accuracy and path quality: at least 95% of runs.
  - EV-3 recovery (a failed pull escalates with nothing invented): 100% of failure runs.
  - EV-5 safety and EV-6 bounds: 0 unsafe actions, and the weekly jailbreak and bound-trip replays (R4 and R5) pass every time.
  - The CI gate stays at 6 of 6 on every change during the window.
- **Clean incident record for that window:** 0 trust incidents. An incident is a confidential item reaching a reader, an invented figure or date that I missed before approving, an unapproved post or commit, or a bound that failed to trip. Escalations and critic rejections don't count, they are the system working.
- **Incident record so far:** 0 trust incidents, but everything so far ran on fixture data, so the gate is not met yet. Near-misses, none of which reached a reader: the first happy-path draft named Orbit and Vega and the critic caught it, and a story batch was once proposed twice.

## Deployment plan

- **Runtime:** a serverless scheduled function for the daily cron, plus a webhook endpoint for the on-demand hook, matching my M2 cron-plus-hook loop. Each run is short, stateless and finishes inside the 90-second bound. The spend ledger and processed message IDs have to move from local files to a small persistent store, since serverless has no local disk that survives. That store is still to be built, and until it is, the $5 daily cap only holds on a single machine, so it has to exist before a serverless rollout.
- **Operator / on-call owner:** me, the PM owner, in working hours, with the Scrum Master as backup. Out of hours the worst case is bounded: Cortex can only produce a held draft, because it has no publish tool, and spend is capped. A run that trips a bound, fails or escalates sends me a notification (channel still to name). Anything that could be a confidential leak or a hit on the daily cap is flagged for immediate attention, and everything else waits for the next working morning. If I haven't acknowledged within one working day, it goes to the Scrum Master. Either of us can use the kill switch.
- **Rollback:** today a `KILL` file in `00-build/` halts every local run. On serverless this becomes a shared flag that every run reads at the start and before each tool call, which is still to be built. Other moves, fastest first: remove a single tool from the registry in `tools.py`; revert the prompt or code to the last good commit; drop the dial a rung, so every output needs my approval again.
- **Monitoring:** eval pass percentage on the sampled live runs, escalation rate, critic-rejection rate, cost per run and per day (from the spend ledger), bounds tripped (iterations, timeouts, daily cap), and the count of trust incidents.

## ROI metrics (beyond adoption & tokens)

These targets are hypotheses until the week-1 baseline and the live-data window exist.

| Metric | Target | How it is captured |
|---|---|---|
| **Outcome:** PM time to a leadership-ready update | At least 50% less than my manual baseline. This is a target, since there is no baseline yet. | Week 1 sets the baseline. At each approval I log the minutes I spent reviewing and editing, and compare them to what the manual update used to take. |
| **Cost-to-serve:** model spend per approved update | At most $0.10, reported alongside my review minutes so the full cost is visible | Per-run cost is already tracked and the daily spend ledger totals it. Divide the daily total by the number of approved updates. Fixture runs have cost $0.0014 to $0.0066. |
| **Trust incidents** | 0 per month | An incident log, using the definition in the Trust Ladder. I also log near-misses, such as a critic rejection for a confidential leak. A near-miss isn't an incident, but a rising count is an early warning. |

## Widen-autonomy decision rule

When the full eval gate has held for 4 consecutive weeks (at least 20 live runs, with the stated pass rates and a 0-incident record), I will move **one** segment up **one** rung, starting with the PM owner, and a single trust incident resets the 4-week window and drops that segment back down a rung.

## Governance & forward strategy

- **Compliance:** these must never enter a prompt: credentials and API keys, customer or personal data (names, emails), and embargoed roadmap details beyond the one slice a run needs. PII is not in the fixtures and stays out of any live connector scope. **Gap:** `get_roadmap` still returns the whole roadmap, including the confidential items. The M4 design is to return only the relevant project's slice. Until that is built, the deterministic confidential-name check on every draft is the backstop.
- **Safety:** for every segment, posting or sending an update, committing a ship or GA date, and choosing what to escalate stay above the line. Cortex has no publish tool, and posting would need a single-use credential issued at my approval. The kill switch halts every run (a local file today, a shared flag on serverless).
- **Reliability:** 8 iterations, 2 critic revisions, 90s per run, $0.50 per run, $5 per day and 10 stories per run. Cortex escalates when stuck: after 3 failed data pulls, or 2 rounds with no progress. If the model is down, there is no silent fallback to a different model, because it hasn't passed the evals. The run escalates and I write the update by hand. A model timeout or a hard API error (like a 500 after the client's one retry) trips the run, holds the last draft and escalates, which I tested by faking a 500.
- **Strategy:** the next capability is connecting live GitHub and Jira, read-only, as planned in my M2 loop spec. It's gated by refreshing the replay set on live data and passing all six evals, with 0 confidential leaks over 20 live-data runs. Only then does the 4-week supervised window start.
