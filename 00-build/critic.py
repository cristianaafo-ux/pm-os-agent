"""Independent validator (M3). A separate model call that never saw the drafting
context, so it can't inherit the draft's blind spots. Returns a pass/fail verdict.
The revision cap that stops a critic<->drafter loop lives in `agent.py`.
"""

from __future__ import annotations

import json

from prompts import CRITIC_SYSTEM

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
    verdict["_usage"] = {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
    }
    return verdict
