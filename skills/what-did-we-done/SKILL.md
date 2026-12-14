---
name: what-did-we-done
description: Summarize what a session, branch or period accomplished, covering outcomes delivered, decisions taken, what was verified and what remains open, from git history, the decision log and the conversation. Use at the end of a session, for standups, handoffs, PR descriptions, or "what did we do".
---

# What Did We Done

Report outcomes the reader cares about, and be honest about what is not done or not proven.

## Principles

1. **Outcomes, not activity.** "Customers can request refunds within 30 days", not "edited refund.ts".
2. **Verified is a claim with proof.** Only list something as verified if a command or check ran.
3. **Open items are first-class.** Unfinished, unverified and deferred work is listed, never buried.
4. **Fit the audience.** Standup = 5 lines. Handoff = full. PR = why-first.

## Gather

- `git log --oneline <base>..HEAD`, `git diff --stat <base>...HEAD`, `git status` for uncommitted work.
- The decision log (`recipe-pls`): decisions, `⚑` items, REVERTED rows.
- Co-Chief's last verdict (rule → status) in Scico sessions.
- The conversation: what the user asked for versus what was delivered.

## Format

```
## Done
- <outcome> — <evidence: commit / file / screenshot>

## Decisions
- <decision> because <reason> (log #n)

## Verified
- <check> → <result>   e.g. `npm test` → 142 passed; BR-01..BR-09 GREEN

## Not done / open
- <item> — <why, and what's needed>

## Watch out
- <risks, ⚑ items needing human review, known flakiness>
```

## Variants

| Audience | Shape |
|---|---|
| Standup | 3 bullets: done, next, blocked |
| Handoff to another session or person | Full format plus where state lives (branches, agent IDs, files) |
| PR description | Hand to `make-pr-baby-like`; this feeds its Why/What/Verified |
| Weekly / period | Group by outcome theme, then by repo; include count of PRs merged |

## Specialized rules

- Map every user request to its status: done, partial, not started, or dropped (with the reason).
- Uncommitted or unpushed work is called out explicitly; it is not "done" for anyone else.
- Reverted attempts appear only if they matter to the reader (they explain a decision).
- Never round up: "mostly works" is listed as partial, with what fails.
- Numbers come from tools (test counts, line counts), not estimates.

## Edge cases

| Situation | Do |
|---|---|
| No git repo | Use the file changes and the conversation; say there's no history |
| Work spans several branches or worktrees | List per branch, with the full ref |
| Session had no outcome (research only) | Report findings and decisions instead of "Done" |
| Conflicting claims (agent said done, tests red) | Tests win; list it as open |

## Done when

A reader who missed the session knows what changed, what is proven, and what they must do next.
