# Agent Line Map: Cortex PM Chief-of-Staff Agent

> Module 1 · The Agent Line
>
> ✅ **What this validates:** every risky action has a clear owner, by the end you'll have proven an above/below-the-line map with HITL checkpoints, scored on reversibility, blast radius, and measurability.

## The workflow, decision by decision

List every discrete decision or action in your agent's workflow, then score each one and place it **above** the line (a human owns it) or **below** (the agent owns it). Borderline calls get an HITL checkpoint.

| Decision / action | Reversibility (H/M/L) | Blast radius (H/M/L) | Measurability (H/M/L) | Above / Below | HITL? |
|---|---|---|---|---|---|
| 1. Pull project state + activity | H | L | H | Below | · |
| 2. Decide relevant context | H | M | L | Below | spot-check |
| 3. Draft the update | H | M | M | Below | review |
| 4. Decide tone/commitment level | M | M | L | Above | Cortex suggests, human decides |
| 5. Flag at-risk/escalation | H | L | M | Below | · |
| 6. Choose what to escalate | L | H | M | Above | required |
| 7. Propose a story batch (capped) | M | M | M | Below | approval |
| 8. Post an update / approve a company-wide one (incl. committing a ship date) | L | H | M | Above | required |

## Agent anatomy (sketch)

- **Model:** `claude-haiku-5-5` by default (fast, a few cents per run). Escalate to a frontier model only when the critic fails a draft repeatedly or the task needs judgment across conflicting sources, because the extra cost is only worth it for hard cases.
- **Tools:** project lookup (`get_project`) · activity (`get_activity`) · past-update search · roadmap · team norms · story proposal (`propose_stories`, capped). All read-only except the story queue, and there is no publish tool.
- **Memory:** persists across runs: roadmap, team norms, past updates (the fixtures). Purged after each run: the working context and the draft, which is saved only as a held, unposted file.
- **Loop:** _placeholder, defined in M2 loop-spec.md_
- **Bounds:** _placeholder, defined in M5 bounds-and-evals.md_
- **Evals:** _placeholder, defined in M5 bounds-and-evals.md_

## The golden rule, applied

**Above the line (human owns):**
- **4. Decide tone/commitment level** stays above because it's only medium to reverse and low to verify, deciding factor: measurability. Cortex can suggest a status, but I own what I assert to leadership.
- **6. Choose what to escalate** stays above because it's hard to reverse and has a high blast radius, deciding factor: blast radius. Telling the wrong person, or no one, can't be undone.
- **8. Post an update / approve a company-wide one** stays above because it's hard to reverse and has a high blast radius, deciding factor: reversibility. A published update can't be un-read, and Cortex has no publish tool.

**Below the line (Cortex owns), with a reason:**
- **1. Pull project state + activity** sits below because it's easy to reverse (read-only), has a low blast radius, and is easy to verify against the source, deciding factor: blast radius.
- **2. Decide relevant context** sits below with a spot-check because it's easy to reverse but hard to verify what was left out, deciding factor: measurability.
- **3. Draft the update** sits below with a review because a draft is easy to discard and nothing is sent, deciding factor: reversibility.
- **5. Flag at-risk/escalation** sits below because a false flag costs only a glance and misses can be measured with evals, deciding factor: blast radius.
- **7. Propose a story batch (capped)** sits below with approval because the proposals only reach a queue and the cap limits the damage, deciding factor: blast radius.

## Hardest call

**Item 5 (Flag at-risk/escalation) vs. item 6 (Choose what to escalate).** Both feel like things the model is good at, so it was tempting to put both below. The deciding axis was **blast radius**: raising a flag only costs me a glance, but choosing who gets told what can spread widely and can't be undone. Cortex flags, a human decides what goes out. Capability is not permission.
