---
name: recall
description: Retrieve earlier decisions, rules and history relevant to the current work, and flag stale ones.
---

# Recall

Before deciding, check whether it was already decided. A user decision is binding until the user changes it; an agent decision can be revisited with new evidence, logged. Report conclusions with sources, never archives.

## Search order (stop when the answer is solid)

1. `CLAUDE.md`, `AGENTS.md`, memory files.
2. `scico/business-rules.md`, `scico/design-decisions.md` (follow superseding rows), `docs/incidents/`.
3. Git: `git log --oneline -20 -- <path>` · `git log -S '<term>'` (when a symbol appeared or vanished) · `git log --grep '<topic>'` · `git blame -L a,b <file>` then read that commit.
4. PRs and issues (review threads hold rejected approaches), then past sessions.

Name the topic and 3–5 terms first (symbols, rule IDs, feature names). Searching the whole repo for "context" is not recall: hand sweeps to `explorer`.

## For each hit

What was decided, when, by whom (user or agent), why, and the source. Then **check it is not stale**: does the named file or function still exist, did the code change after that date? Memory that names a file is a claim to verify. When code and memory disagree, code says what *is*; ask whether the memory says what *should be*.

## Output, about 15 lines

```
Recall: refunds
- BR-08 refund window 30 days store-local, inclusive (business-rules.md, user-confirmed 2026-12-01)
- Decision 14: no Redis cache for refunds (design-decisions.md; bench evidence)
- STALE: memory says RefundService in src/pay/service.ts; moved to src/refunds/ (commit a1b2c3)
- Rejected before: async refund queue (PR review: provider rate limits)
Nothing found on: partial refunds
```

Rejected approaches are as valuable as accepted ones. Two sources that conflict are both reported, newest authoritative first. A decision with no recorded reason is "decided, reason unknown", never an invented one. "Nothing found" is a valid answer in one line. No git: docs and memory only, and say so. Limit history to the area's paths and about six months unless asked.
