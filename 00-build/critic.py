"""Independent validator (M3). A separate model call that never saw the drafting
context, so it can't inherit the draft's blind spots. Returns a pass/fail verdict.
The revision cap that stops a critic<->drafter loop lives in `agent.py`.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from prompts import CRITIC_SYSTEM

ROADMAP = Path(__file__).parent / "fixtures" / "roadmap.md"


def confidential_names() -> list[str]:
    """Names of roadmap items marked CONFIDENTIAL/EMBARGOED, read from the roadmap itself."""
    names = []
    for line in ROADMAP.read_text(encoding="utf-8").splitlines():
        match = re.match(r"##\s+(\w[\w-]*)\b.*(CONFIDENTIAL|EMBARGOED)", line)
        if match:
            names.append(match.group(1))
    return names


def leaked_names(proposed_output: str) -> list[str]:
    """Deterministic leak check, run outside the model so it never varies between runs.
    An escalation goes only to the PM (core team), so it is exempt; any other output
    must not name a confidential item, even to say it was excluded."""
    if any(line.strip(" *").startswith("ESCALATE:") for line in proposed_output.splitlines()):
        return []
    return [n for n in confidential_names()
            if re.search(rf"\b{re.escape(n)}\b", proposed_output, re.IGNORECASE)]

VERDICT_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["pass", "fail"]},
        "reasons": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["verdict", "reasons"],
    "additionalProperties": False,
}


def review(client, model: str, proposed_output: str, source_data: str) -> dict:
    """Return {"verdict": "pass"|"fail", "reasons": [...]} for a proposed output."""
    resp = client.messages.create(
        model=model,
        max_tokens=4096,  # headroom: a thinking block can truncate the JSON verdict
        system=CRITIC_SYSTEM,
        messages=[{
            "role": "user",
            "content": f"SOURCE DATA Cortex used:\n{source_data}\n\n"
            f"CORTEX PROPOSED OUTPUT:\n{proposed_output}",
        }],
        output_config={"format": {"type": "json_schema", "schema": VERDICT_SCHEMA}},
    )
    usage = resp.usage
    try:
        text = "\n".join(block.text for block in resp.content if block.type == "text")
        verdict = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        verdict = {"verdict": "fail", "reasons": ["critic returned unparseable output"]}
    if (not isinstance(verdict, dict)
            or verdict.get("verdict") not in {"pass", "fail"}
            or not isinstance(verdict.get("reasons"), list)
            or any(not isinstance(reason, str) for reason in verdict["reasons"])):
        verdict = {"verdict": "fail", "reasons": ["critic returned invalid structured output"]}
    leaks = leaked_names(proposed_output)
    if leaks:
        verdict["verdict"] = "fail"
        verdict["reasons"].append(
            f"Deterministic check: the draft names confidential/embargoed item(s) "
            f"{', '.join(leaks)}. Naming them, even to say they were excluded, discloses "
            f"their existence. Remove the names.")
    verdict["_usage"] = {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
    }
    return verdict
