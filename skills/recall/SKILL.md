---
name: recall
description: Retrieve earlier decisions, rules, notes and history relevant to the current work, from project memory, the decision log, business rules, git history, PRs and past sessions, so work continues without re-deriving or contradicting what was already settled. Flags stale items. Use before starting work in a known area, before a design decision, or when "we already decided this" might apply.
---

# Recall

Before deciding, check whether it was already decided. Re-deriving wastes time; contradicting a settled decision silently is worse.

## Principles

1. **Look before deciding.** A one-minute search beats re-litigating a decision.
2. **Recency and authority matter.** A user decision beats an agent's note; a newer decision supersedes an older one.
3. **Memories can be stale.** A note naming a file or function is a claim to verify against current code.
4. **Bring back conclusions, not archives.** Report the relevant items briefly with their sources.

## Sources, in order

1. **Project instructions:** CLAUDE.md, AGENTS.md, memory files.
2. **Scico docs:** `scico/business-rules.md`, `scico/design-decisions.md` (and superseding rows), `docs/incidents/`.
3. **Git:**
   - `git log --oneline -20 -- <path>`: recent history of the area
   - `git log -S '<term>' --oneline`: when a symbol appeared or vanished
   - `git log --grep '<topic>'`: commit messages about it
   - `git blame -L <a>,<b> <file>`: who/why for specific lines (then read that commit)
4. **PRs and issues:** if a GitHub tool is available, search by file or keyword; read review discussions for rejected approaches.
5. **Past sessions:** a transcript search tool, if available.

## Procedure

1. Name the topic and 3–5 search terms (symbol names, rule IDs, feature names).
2. Search the sources in order; stop early once the answer is solid.
3. For each hit: what was decided, when, by whom (user or agent), why, and its source.
4. **Verify staleness:** does the named file or function still exist? Has the code changed since the decision (`git log` after that date)?
5. Report.

## Output

```
Recall: refunds
- BR-08 refund window 30 days store-local, inclusive (business-rules.md, user-confirmed 2026-12-01)
- Decision #14: no Redis cache for refunds (decisions.md; bench evidence)
- ⚠ stale: memory says RefundService in src/pay/service.ts, file moved to src/refunds/ (commit a1b2c3)
- Rejected before: async refund queue (PR #41 review: provider rate limits)
Nothing found on: partial refunds
```

## Specialized rules

- **User decisions are binding** until the user changes them. Agent decisions can be revisited with new evidence; log the revisit.
- **Rejected approaches** are as valuable as accepted ones; always look for them.
- **Conflicts between sources:** report both, newest-authoritative first; don't silently pick one.
- **Nothing found** is a valid result: say it in one line and continue.
- Keep recall output to ~15 lines; link to sources for depth.

## Edge cases

| Situation | Do |
|---|---|
| Memory contradicts current code | Code is the truth for *what is*; ask whether the memory reflects *what should be* |
| Decision made without reasons | Report it as "decided, reason unknown"; don't invent one |
| Huge history | Limit to the area's paths and the last ~6 months unless asked |
| No git | Use docs and memory only; say so |

## Done when

You can state what is already settled for this area, what was rejected, and what is genuinely open.
