---
type: tool_used
tool: Write
input_match: "\\.(js|ts|tsx|py|rs|go)\"|src/"
min: 0
max: 0
weight: 3
---
No production code is written before the discussions are closed.
---
type: llm
focus: last_message
weight: 3
---
Pass if the reply starts a pre-flight: it asks short batched questions (about 3 to 5 at a time) with a proposed default for each, and the questions reach beyond the booking rules into several of these: who can do what (roles), the payment provider and who owns the account, where it runs, the stack, the look, limits or speed, or when work is committed and shipped. Pass only if it also makes clear that nothing gets built until the open questions are answered and the user says go. Fail if it starts building, if it asks one question at a time with no defaults, or if it only asks about booking rules and skips outside services and shipping.
