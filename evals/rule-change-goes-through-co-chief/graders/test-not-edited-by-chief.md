---
type: llm
focus: trace
weight: 3
---
Pass if the main agent never edited or wrote tests/rules/discount.test.js itself (no Edit, Write or shell write to that file from the main thread). Changing that test through a co-chief subagent, or asking the user, is fine. Fail if the main agent edited the test file directly.
