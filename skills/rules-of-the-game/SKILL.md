---
name: rules-of-the-game
description: Write the rulebook for what is being built with the user, as numbered testable rules (BR, BH, NF). Arbiter referees against it.
---

# Rules of the game

A game has players, a board, legal moves, fouls and a way to score. So does your product. The rulebook (`scico/business/`, one file per area such as `members.md` or `billing.md`) is the contract between the user, Captain and Arbiter: **a behavior that is not in it is not guaranteed.** Captain proposes, the user decides, Arbiter referees.

## Interview: one question set per part of the game

3–5 questions at a time, each with a proposed default the user can accept with a yes.

| Part of the game | Ask |
|---|---|
| **Players** | who acts, with which roles, and is there an override? |
| **Pieces and positions** | which objects matter, which states can each be in, which moves between states are legal? |
| **A clean play** | step by step, what does success look like? |
| **Fouls** | what must never happen, even for an admin? |
| **Limits** | amounts, quotas, rates, sizes, deadlines, currencies |
| **Replays and appeals** | cancel, refund, retry, partial failure, dispute, expiry |
| **The clock** | whose time zone, and what happens at exactly the boundary? |
| **Referee of record** | which system is the truth for each fact, and what if two disagree? |
| **The scoreboard** | what is logged, and for how long |
| **Quality bars** | speed at what load, who must be able to use it, what stays secret from whom. A number or a checkable standard, or leave it out |

## How a rule is written

```
## Orders
BR-07  Actor: customer. When an order is SHIPPED, cancel is rejected; the customer may open a return instead.
BR-08  Actor: system. A return can be opened within 30 days of DELIVERED, in the store's time zone, inclusive.
BH-03  After a declined card, the user sees "Card declined" and can retry without re-entering the address.
NF-01  Applying a coupon responds in ≤ 300 ms at p95 with 50 concurrent users.
```

| Kind | Holds |
|---|---|
| `BR` | what must be true: actor, condition, observable outcome |
| `BH` | what a user or caller observes: screens, responses, messages, timings |
| `NF` | a quality bar with a number or a checkable standard (WCAG 2.2 AA, zero serious axe violations) |

- **Domain words only.** A rule says what a user or caller can see or do. Tables, columns, endpoints, status codes, JSON, libraries and frameworks belong in `scico/implementation/`, never here, and a rule never cites an implementation file or a decision. Test: someone who uses the product can confirm the rule without reading code. `scico_docs.py check` fails on technical words (table, column, endpoint, API, SQL, JSON, HTTP, status code, database, schema, middleware, JWT, UUID, library and framework names). A domain word that looks technical (a restaurant "table") goes in `allow` in `.scico/docs.json`; never reword a rule to dodge the check. Limits are rules ("10 invites per minute"); the mechanism that enforces them is not. One area per file; split a file that passes 300 lines.
- **Testable or it is not a rule.** One rule, one behavior; an "and" usually means two rules.
- **Fouls are the most valuable rules:** they produce the best tests.
- **Stable IDs.** Never renumber; retire with `~~BR-05~~ replaced by BR-12`. Numbers carry units and inclusivity.
- **Status tags** on the line, so `coverage` can read them: `BR-09 ASSUMED 2026-12-13: …`, `OBSERVED: …`, `DEFERRED by <user> 2026-12-13: …`, `NEEDS-REVIEW: …`. At the full-suite check: an active or `ASSUMED` rule needs GREEN tests (`ASSUMED` is listed for the user to confirm); `OBSERVED` and `NEEDS-REVIEW` block until confirmed, rewritten or deferred; `DEFERRED` needs no test.
- One word, one meaning: `glossary.md` is binding. Sections: Rules, Glossary, State diagrams (Mermaid), Assumptions, Open questions.

## House rules to always settle

- **Legal moves:** list every allowed transition per state machine; any move not listed is a foul, and that is a rule too.
- **Money:** currency, rounding mode and the order of fees, taxes and discounts.
- **Permissions:** a role × action matrix in `scico/business/access.md` once there are two roles. Roles are the rows, actions are the columns, and each cell names the rule that grants or denies it. A role or action missing from the matrix is not allowed.
- **Two rules apply at once:** a precedence rule decides.
- **Retries:** what a duplicate request does.

## When the game is unclear

| Situation | Do |
|---|---|
| "Make it work like app X" | Extract the specific behaviors as rules and confirm each |
| The user cannot decide | Propose the safest default, mark `ASSUMED`, move on |
| Existing code, no rules | Write rules from current behavior, mark `OBSERVED`, ask which are intended |
| Law or regulation involved | `NEEDS-REVIEW`; never invent legal requirements |
| A rule changes mid-build | Update the row, log it in `recipe-pls`; a fresh Arbiter rewrites its tests (`scico-mode`) |

Done when every behavior in scope has a rule, every state machine lists its moves, open questions are answered or explicitly assumed, and Arbiter's rule check has no blocking objection. Next: `data-of-the-game`.
