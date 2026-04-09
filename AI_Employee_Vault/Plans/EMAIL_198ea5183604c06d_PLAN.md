# Action Plan: EMAIL_198ea5183604c06d

## Source Item
---
type: email
from: Areeba Fatima <notifications@github.com>
subject: Re: [openai/openai-agents-python] Calling agents as tools fails with "The tool returned an error" (Issue #1565)
received: 2026-02-24T20:59:53.926526
priority: high
status: pending
message_id: 198ea5183604c06d
---

## Email from Areeba Fatima <notifications@github.com>

**Subject:** Re: [openai/openai-agents-python] Calling agents as tools fails with "The tool returned an error" (Issue #1565)

**Received:** Tue, 26 Aug 2025 23:57:46 -0700

## Content

AREEBA-FATIMA left a comment (openai/openai-agents-python#1565)



I ran into the same issue when calling agents as tools. The root cause is that each Agent requires its own model configuration, but in the current example no model was passed into the sub-agents (spanish_agent and french_agent).



When using Gemini’s API key through the OpenAI-compatible endpoint, tools don’t work out-of-the-box because Gemini doesn’t fully support the agent-as-tool pattern. The fix is to explicitly configure th...

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing

---

*Created by Gmail Watcher*


## Analysis
This item requires the following actions:

## Recommended Actions
- [ ] Review the item details
- [ ] Determine priority level
- [ ] Assign to appropriate team member
- [ ] Set deadline
- [ ] Track progress

## Status
- Created: 2026-02-25T10:33:26.878463
- Status: Pending Review
- Priority: High

## Next Steps
1. Review this plan
2. Move to Pending_Approval if action needed
3. Move to Done when completed
