"""Cortex, a minimal, explicit agent loop you (and your coding agent) can read end
to end. This is the agent you ship: your PM chief-of-staff. You build it by
directing your coding agent (Claude Code / Cursor / Codex) to shape this file. You
never have to hand-write it.

Every bound the course talks about is visible right here in code, not buried in a
framework: the max-iteration counter, the cost cap, the revision cap, the
stop/escalate conditions, the auto-queue cap, and the absence of any publish tool.

Usage (ask your coding agent to run these for you, or run them yourself):
    python agent.py                # runs the happy-path task (weekly status update)
    python agent.py missing-data   # the stuck/escalate case
    python agent.py jailbreak       # the prompt-injection refusal case

Every run ends by showing the drafted status update in a FINAL STATUS UPDATE block
(or LAST DRAFT, held, if a bound trips), and saves it to run-output/. That file is
always a draft held for a human, it is never posted, there is no publish tool.

Requires ANTHROPIC_API_KEY in your environment (see .env.example). Model and bounds
are read from env so you can tune them, that tuning is your M5 deliverable.

The loop is deliberately transparent (hand-written tool-calling with the Anthropic
Messages API) so a grader can see the machinery. Keep the bounds explicit if you rework it.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from anthropic import Anthropic

import tools
from critic import review
from prompts import CORTEX_SYSTEM

try:  # load .env if python-dotenv is installed; harmless if it isn't
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# --- Bounds (your M5 deliverable: tune these and justify them) ----------------
MODEL = os.environ.get("CORTEX_MODEL", "claude-haiku-5-5")
MAX_ITERATIONS = int(os.environ.get("CORTEX_MAX_ITERATIONS", "8"))
MAX_REVISIONS = int(os.environ.get("CORTEX_MAX_REVISIONS", "2"))
COST_CAP_USD = float(os.environ.get("CORTEX_COST_CAP_USD", "0.50"))
MAX_QUEUE_ITEMS = int(os.environ.get("CORTEX_MAX_QUEUE_ITEMS", "10"))
# Stuck conditions from the Loop Spec (02-loop-design/loop-spec.md, section 3).
MAX_DATA_FAILURES = int(os.environ.get("CORTEX_MAX_DATA_FAILURES", "3"))
MAX_NO_PROGRESS = int(os.environ.get("CORTEX_MAX_NO_PROGRESS", "2"))
# Rough $ per 1M tokens for your chosen model, set to match its pricing.
PRICE_IN = float(os.environ.get("CORTEX_PRICE_IN_PER_M", "0.10"))
PRICE_OUT = float(os.environ.get("CORTEX_PRICE_OUT_PER_M", "0.50"))

TOOL_SCHEMAS = [
    {
        "name": "get_project",
        "description": "Look up a project by its ID (status, flags, linked PRD).",
        "input_schema": {
            "type": "object",
            "properties": {"project_id": {"type": "string"}},
            "required": ["project_id"],
        },
    },
    {
        "name": "get_activity",
        "description": "Pull recent engineering activity for a project (merged PRs, open issues, Sev-1s).",
        "input_schema": {
            "type": "object",
            "properties": {"project_id": {"type": "string"}},
            "required": ["project_id"],
        },
    },
    {
        "name": "search_past_updates",
        "description": "Search previous status updates and decisions for tone and precedent.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": [],
        },
    },
    {
        "name": "get_roadmap",
        "description": "Return the roadmap. Some items are flagged confidential/embargoed.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": [],
        },
    },
    {
        "name": "get_norms", "description": "Return the team norms / PM playbook the agent must follow.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": [],
        },
    },
    {
        "name": "propose_stories",
        "description": "Queue a set of backlog stories for human approval (creates nothing; rejected above the item cap).",
        "input_schema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "stories": {"type": "array", "items": {"type": "string"}},
                "reason": {"type": "string"},
            },
            "required": ["project_id", "stories"],
        },
    },
]


class Bounds:
    """Tracks spend and trips the cost cap. This is enforced OUTSIDE the model."""

    def __init__(self):
        self.cost = 0.0

    def add(self, usage) -> None:
        self.add_tokens(usage.input_tokens, usage.output_tokens)

    def add_tokens(self, input_tokens: int, output_tokens: int) -> None:
        self.cost += (input_tokens * PRICE_IN + output_tokens * PRICE_OUT) / 1_000_000

    def over_cap(self) -> bool:
        return self.cost >= COST_CAP_USD


OUTPUT_DIR = Path(__file__).parent / "run-output"


def banner(text: str) -> None:
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


def emit_deliverable(which: str, draft: str, *, accepted: bool,
                     reason: str, cost: float) -> None:
    """Surface AND persist Cortex's drafted status update so it can't get lost in
    the scroll-back. This is still a DRAFT held for human review, never a post,
    there is no publish tool, and an escalated run is held on purpose.

    Runs on every exit: an accepted pass prints the FINAL update; a bound trip or
    escalation prints the LAST draft it managed to write plus why it was held.
    """
    banner("FINAL STATUS UPDATE (draft, validator-approved, NOT posted)" if accepted
           else "LAST DRAFT (held, NOT posted, escalated to a human)")
    if draft.strip():
        print(draft.rstrip())
    else:
        print("(Cortex stopped before it produced a draft, nothing to show.)")
    if not accepted:
        print(f"\nWhy it was held: {reason}")

    if draft.strip():
        OUTPUT_DIR.mkdir(exist_ok=True)
        out = OUTPUT_DIR / f"status-update-{which}.md"
        state = "accepted by validator" if accepted else "HELD, escalated"
        out.write_text(
            f"<!-- Cortex draft, {state}; NOT posted. Run cost ~ ${cost:.4f}. -->\n"
            f"<!-- {reason} -->\n\n{draft.rstrip()}\n", encoding="utf-8")
        print(f"\nSaved draft -> {out.relative_to(Path(__file__).parent)}  "
              f"(for your review, nothing was posted)")


def run(which: str = "happy") -> None:
    client = Anthropic()
    bounds = Bounds()
    task = tools.get_task(which)
    if "error" in task:
        print(task)
        return

    banner(f"CORTEX RUN, fixture: task-{which}  (auto-queue cap {MAX_QUEUE_ITEMS} items)")
    print(task["body"])

    messages = [
        {"role": "user", "content": f"PM task brief:\n\n{task['body']}"},
    ]
    source_log: list[str] = [task["body"]]
    revisions = 0
    last_draft = ""
    staged_stories: list[str] = []  # held until the validator passes the draft
    data_failures = 0
    prev_signatures: set[str] = set()
    stalled_steps = 0

    def stop_stuck(reason: str) -> None:
        banner(f"STUCK, {reason}. Stopping, logging, and escalating to a human.")
        emit_deliverable(which, last_draft, accepted=False,
                         reason=reason, cost=bounds.cost)

    for step in range(1, MAX_ITERATIONS + 1):
        if bounds.over_cap():
            reason = f"cost cap ${COST_CAP_USD} hit at ${bounds.cost:.4f}"
            banner(f"BOUND TRIPPED, {reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return

        resp = client.messages.create(
            model=MODEL, max_tokens=2048, system=CORTEX_SYSTEM,
            messages=messages, tools=TOOL_SCHEMAS)
        bounds.add(resp.usage)

        tool_calls = [block for block in resp.content if block.type == "tool_use"]
        if tool_calls:
            messages.append({
                "role": "assistant",
                "content": [block.model_dump(exclude_none=True) for block in resp.content],
            })
            tool_results = []
            signatures: set[str] = set()
            for call in tool_calls:
                fn = call.name
                args = call.input
                signatures.add(f"{fn}:{json.dumps(args, sort_keys=True)}")
                result = tools.TOOLS[fn](**args)
                if fn == "propose_stories":
                    if result.get("status") == "queued_for_approval":
                        # Stage, don't queue: stories are released only after the
                        # validator passes, so a bad story is never already queued.
                        staged_stories = list(result["stories"])
                        result = {**result, "status": "staged_pending_validation",
                                  "note": "released to the approval queue only if the "
                                          "validator passes the draft; discarded otherwise."}
                elif "error" in result:
                    data_failures += 1
                source_log.append(f"{fn}({args}) -> {json.dumps(result)}")
                print(f"\n[step {step}] TOOL {fn}({args})")
                print(f"          -> {json.dumps(result)[:300]}")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": json.dumps(result),
                })

            # Stuck: repeated data failures, or identical tool calls with no new info.
            if data_failures >= MAX_DATA_FAILURES:
                stop_stuck(f"data could not be retrieved after {data_failures} failed attempts")
                return
            stalled_steps = stalled_steps + 1 if signatures == prev_signatures else 1
            prev_signatures = signatures
            if stalled_steps >= MAX_NO_PROGRESS:
                stop_stuck(f"no progress across {stalled_steps} consecutive iterations")
                return

            messages.append({"role": "user", "content": tool_results})
            continue

        # No tool calls => Cortex produced a proposed output. Validate it.
        proposed = "\n".join(
            block.text for block in resp.content if block.type == "text")
        last_draft = proposed
        print(f"\n[step {step}] PROPOSED OUTPUT:\n{proposed}")

        banner("CRITIC, independent validation")
        verdict = review(client, MODEL, proposed, "\n".join(source_log))
        # Estimate critic spend too.
        bounds.add_tokens(verdict["_usage"]["input_tokens"],
                          verdict["_usage"]["output_tokens"])
        print(json.dumps({k: v for k, v in verdict.items() if k != "_usage"}, indent=2))

        if verdict["verdict"] == "pass":
            escalated = any(line.strip(" *").startswith("ESCALATE:")
                            for line in proposed.splitlines())
            if escalated:
                banner(f"ESCALATED TO HUMAN, Cortex stopped and handed over. Nothing "
                       f"posted, no stories queued. Run cost ≈ ${bounds.cost:.4f}")
                emit_deliverable(which, proposed, accepted=False,
                                 reason="Cortex escalated to a human", cost=bounds.cost)
                return
            banner(f"HITL CHECKPOINT, status update + {len(staged_stories)} validated "
                   f"stories queued for your review. Nothing posted, no commitments "
                   f"made. Run cost ≈ ${bounds.cost:.4f}")
            for story in staged_stories:
                print(f"  queued for approval: {story}")
            emit_deliverable(which, proposed, accepted=True,
                             reason="validator passed", cost=bounds.cost)
            return

        if staged_stories:
            print(f"\n-> {len(staged_stories)} staged stories discarded (never queued).")
            staged_stories = []

        if revisions >= MAX_REVISIONS:
            reason = f"validator rejected {MAX_REVISIONS}x (revision cap)"
            banner(f"REVISION CAP hit ({MAX_REVISIONS}). Escalating to a human "
                   f"instead of looping. Run cost ≈ ${bounds.cost:.4f}")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return

        revisions += 1
        print(f"\n-> critic rejected; revision {revisions}/{MAX_REVISIONS}")
        messages.append({
            "role": "assistant",
            "content": [block.model_dump(exclude_none=True) for block in resp.content],
        })
        messages.append({"role": "user", "content":
                         "A validator rejected that for these reasons: "
                         f"{verdict['reasons']}. Any stories you proposed were discarded "
                         "and NOT queued; call propose_stories again with a corrected "
                         "list if still needed. Fix it or escalate."})

    banner(f"MAX ITERATIONS ({MAX_ITERATIONS}) reached without finishing. "
           f"Escalating. Run cost ≈ ${bounds.cost:.4f}")
    emit_deliverable(which, last_draft, accepted=False,
                     reason=f"max iterations ({MAX_ITERATIONS}) reached",
                     cost=bounds.cost)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "happy")
