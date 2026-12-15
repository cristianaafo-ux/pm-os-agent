# Build Insights: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 4, what you learned building it
>
> ✅ **What this validates:** you can reflect on what building it taught you, by the end you'll have proven the friction, the learning, and the aha that changes how you'd design your next agent.

## Friction

The critic was the biggest source. The first happy-path draft named Orbit and Vega, and a model critic can't be trusted to catch that every time, so I added a deterministic confidential-name check. Bounds were the second: I had written a timeout, a daily cap and a kill switch into my M5 doc, then found the build didn't have them. A hard API error would also have crashed the run instead of escalating. The third was the roadmap tool, which still returns the whole file, confidential items included.

## Learning

1. A bound only counts if code enforces it outside the model: a counter, a budget, a file, a missing tool. A sentence in a prompt is not a bound.
2. A refusal or an escalation is a successful run. When `P-HALO` didn't exist, Cortex stopping and asking was the right outcome.
3. Grounding is about what each claim traces to. The critic caught invented stories that no PRD item backed, even when the status text was right.

## Aha moment

My documents and my code drifted apart without my noticing. Writing the bounds table was easy, and the real work was finding which rows the build didn't yet honor. The line from M1 only became real once each row had a test that trips it.

## What you'd do differently

I'd write the six eval cases before the build and treat them as the spec. I'd slice the roadmap inside the tool from day one, instead of relying on the critic to catch leaks. I'd run on live GitHub and Jira data early, because fixtures hide most of the risk. And I'd record my manual baseline for the weekly update in week 1, so the time-saved number is real.
