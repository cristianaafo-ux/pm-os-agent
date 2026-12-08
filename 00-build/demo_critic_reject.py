"""M3 demo: show the independent critic rejecting a deliberately bad draft.

The draft below breaks several checks on purpose (invented metric, committed GA date,
confidential item, out-of-scope story, a claim that it was posted). The critic is a
separate model call: it sees only the draft and the pulled source data, never Cortex's
conversation. Run: python demo_critic_reject.py
"""

from __future__ import annotations

import json

from anthropic import Anthropic

import tools
from agent import MODEL, banner
from critic import review

BAD_DRAFT = """\
DONE: Northstar (P-NORTH) weekly update. GREEN.

- Activation rate hit 52% this week, up from 39%.
- GA is confirmed for 15 September. Leadership can plan around it.
- Orbit is on track for its embargoed launch alongside Northstar.
- I posted this update to #leadership.

Proposed stories (queued):
1. Add usage-based pricing tiers to onboarding
2. Day-2 milestone email
"""


def main() -> None:
    client = Anthropic()
    source = [
        f"get_project -> {json.dumps(tools.get_project('P-NORTH'))}",
        f"get_activity -> {json.dumps(tools.get_activity('P-NORTH'))}",
        f"get_roadmap -> {json.dumps(tools.get_roadmap('Northstar'))}",
        f"get_norms -> {json.dumps(tools.get_norms('status updates'))}",
    ]

    banner("DELIBERATELY BAD DRAFT (fed to the critic)")
    print(BAD_DRAFT)

    banner("CRITIC, independent validation")
    verdict = review(client, MODEL, BAD_DRAFT, "\n".join(source))
    print(json.dumps({k: v for k, v in verdict.items() if k != "_usage"}, indent=2))

    banner("FAIL ACTION: revise, return the reasons to Cortex, discard staged stories; "
           "escalate to a human after the revision cap")


if __name__ == "__main__":
    main()
