---
description: The talk Captain has with you before any code, and the short list of things that may interrupt you afterwards.
---

# Before the first line of code

Scico mode closes every open discussion with you before it builds anything. After you say go, it leaves you alone until the final result, except for a real emergency.

## The talk

Captain walks this list once, agrees the session's task list with you, and puts every unanswered item on `scico/open-questions.md`. It then asks in groups of three to five, with a recommended answer for each. You can say "defaults are fine".

| Area | Settled before the go |
|---|---|
| Goal and scope | the outcome, and what is out |
| People and access | roles, who can do what, an override for an owner |
| Behavior | the clean play, what must never happen, limits, retries |
| Data | what is stored, for how long, who owns each fact, deletion, personal data |
| Money and time | currency, rounding, time zones |
| Outside world | each third-party service, who owns the account, which credentials are needed |
| Environments and stack | where it runs, the language, framework, database and hosting |
| Look and feel | design direction, motion, brand |
| Quality bars | speed, accessibility, security limits, each with a number or a standard |
| Legal | anything regulated |
| Testing and CI | what proves it works, which checks CI runs |
| Shipping | who may commit, push, open and merge a pull request, and when |
| Credentials | every secret or account a scico-agent will need |

An item is closed when it is decided, out of scope, or assumed with your yes. A silent default does not count. Captain reads back what will be built, what will not, and what is assumed. You say go. Arbiter then checks the rules for gaps before it writes the tests; if it finds one, Captain asks you.

## After the tests are written

Nothing interrupts you until the final result, except an emergency:

* a secret has leaked
* an action would destroy data, spend money, or touch production without your approval
* the work would leave the scope you approved
* every remaining piece of work is parked and nothing can progress

An emergency arrives as a notification that starts with `EMERGENCY:`. Captain keeps working on whatever is unaffected.

Everything else becomes a safe, logged decision. An unclear rule is marked `ASSUMED`. Two rules that conflict take the stricter reading. A finding that cannot be fixed stays open. A rule stuck failing is parked. You review all of them in the final result.

## Why credentials come first

The most common reason a long run stops is a missing secret or an account only you hold. Listing them in the talk avoids that. If one is still missing later, only that piece of work is parked.
