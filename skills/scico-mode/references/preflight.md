# Pre-flight: every discussion closes before the first builder starts

Phase 1 ends when nothing is left to ask. After the user says go, Captain does not ask again until an emergency (below). Anything not settled before the go becomes a guess later, so the pre-flight finds the questions while the user is present.

## How it runs

1. **Sweep.** Captain walks the checklist below once, as a batch, and writes every unanswered item to `scico/open-questions.md` as a `Q-xx` row with a proposed default.
2. **Ask in groups.** 3–5 questions at a time, each with a recommended default the user can accept with a yes. Group by topic, not by checklist order.
3. **Close each item.** An item is closed when it is **decided** (filed in its layer), **out of scope** (filed in `scope-and-constraints.md`), or **assumed with the user's yes** (`ASSUMED`, and the user said "use your defaults" or confirmed the row). A silent default is not closed.
4. **Arbiter `CHALLENGE`** runs on the whole first batch before the go, so contradictions surface while the user is here.
5. **Ready check.** `open-questions.md` has no row without an answer or an `ASSUMED` the user confirmed. `scico_docs.py check` reports no problem. Captain reads the list back in one message: what will be built, what will not, what is assumed. The user says go.

One explicit go covers rules, design, architecture, and the shipping policy below. No builder is spawned before it.

## The checklist

| Area | Settle |
|---|---|
| **Goal and scope** | the outcome in one sentence; what is out of scope; the first thing a user does |
| **People and access** | roles, who can do what, an override for an owner; the permission matrix once there are two roles |
| **Behavior** | the clean play, the fouls, limits, replays (`rules-of-the-game` interview) |
| **Data** | what is stored, for how long, who owns each fact, deletion and export, personal data |
| **Money and time** | currency, rounding, time zones, boundaries (only if the product has them) |
| **Outside world** | each third-party service, who owns the account, and which credentials are needed and when |
| **Environments** | where it runs, how many environments, who deploys |
| **Stack** | language, framework, database, hosting; the user's constraints, with a recommendation for the rest |
| **Look and feel** | design direction, motion personality, brand; an artifact if the answer is visual (`artifact`, pre-build only) |
| **Quality bars** | speed at what load, accessibility standard, security and privacy limits (a number or a checkable standard) |
| **Legal and compliance** | anything regulated; `NEEDS-REVIEW`, never invented |
| **Testing and CI** | what proves it works, which checks CI runs, who maintains the verify skill |
| **Shipping** | commit, push, PR, merge and release: who may do each, and when (default: only when the user asks) |
| **Credentials and access** | every secret, account or approval a builder will need; the user supplies them now or names where they live |
| **What interrupts the user** | the emergency list below; the user can add or remove items |

## Credentials and access now, not later

The most common cause of a mid-run stop is a missing secret or an account only the user holds. List them in the pre-flight. A builder that needs one later parks that slice with `SKIPPED` (see `scicobook`) and the run carries on with the others. It never stops the whole run to ask.

## Emergency: the only reasons to interrupt after the go

Captain interrupts the user, with a PushNotification that begins `EMERGENCY:`, only for one of these:

| Emergency | Why it cannot wait |
|---|---|
| A secret has leaked: it is in a diff, a log, a prompt or a public place | it must be rotated now |
| An action would destroy data, spend money, or touch production, and nothing in the go covered it | irreversible |
| The work would leave the approved scope in a way the user would object to (a new paid service, a change to a different repo or account) | the go did not cover it |
| Every remaining slice is parked and no further progress is possible | continuing would only burn budget |
| The spawn budget in `scico-mode` is exhausted | the loop is not converging |

Everything else is a conservative decision logged with ⚑ and reported in the final result: an ambiguous rule becomes `ASSUMED`, a contradiction takes the stricter reading, an unfixable finding stays open, a stuck rule is parked. After an emergency message, Captain keeps working on whatever is unaffected and does not wait for an answer unless every slice is blocked.
