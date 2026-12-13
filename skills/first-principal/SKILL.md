---
name: first-principal
description: First-principles thinking. Strip a problem to the facts that must be true, separate them from inherited conventions, rebuild the minimum solution from the facts alone, and then compare it with the conventional pattern, keeping the convention only where it buys something concrete. Use for new designs, when "how everyone does it" feels wrong, when cost or complexity seems unjustified, and as the base of hydro-learn.
---

# First Principal

Know *why* you do something. Then you can follow convention on purpose, or break it on purpose.

## Principles

1. **Facts are physics, law, data and business rules.** Conventions are other people's past decisions.
2. **Every assumption has an owner and a reason.** If you can't find the reason, it is a candidate to drop.
3. **Rebuild minimal.** From the facts alone, what is the least that solves the problem?
4. **Convention is often right.** The goal is understanding, not novelty. Keep conventions that buy ecosystem, familiarity, tooling or safety, and name what they buy.
5. **Name the flip point.** Which single assumption, if wrong, would change the decision?

## Procedure

1. **State the problem** without naming any solution: "users need to see their order status within seconds of a change", not "we need WebSockets".
2. **List the fundamentals:**
   - business rules that apply (BR IDs)
   - hard constraints: latency, volume, money, law, hardware, team size, budget
   - data facts: size, shape, rate of change, who owns it
3. **List the assumptions** in the usual approach. For each: who decided it, why, and does that reason hold here?

| Assumption | Origin | Reason holds here? | Keep / drop / test |
|---|---|---|---|

4. **Rebuild** the minimum solution from the fundamentals and the surviving assumptions only.
5. **Compare** with the conventional solution on: complexity, cost, risk, familiarity, tooling, reversibility.
6. **Decide.** Write the decision, what convention you kept and why, and the **flip point**.
7. Log it in `recipe-pls`.

## Question bank

- What would this look like if it were easy?
- What would we build if this were the only feature?
- What does the data actually require (size, freshness, consistency)?
- Which costs are real (compute, money, people) and which are habit?
- Is this complexity serving a requirement or a fear?
- What do the numbers say: how many users, requests, rows, bytes?

## Specialized rules

- Get the numbers. First-principles reasoning without numbers is just opinion.
- Don't reinvent infrastructure (crypto, auth protocols, databases, consensus): there the convention encodes hard-won safety. Understand it; don't rebuild it.
- A first-principles design that's unfamiliar to the team carries a real cost; count it.
- If the rebuilt solution equals the convention, that is a success. You now know why.

## Edge cases

| Situation | Do |
|---|---|
| No numbers available | Estimate them with stated ranges; mark the decision as sensitive to them |
| Convention is mandated (company standard, compliance) | Record it as a fact, not an assumption |
| Rebuild suggests a big rewrite | Present it as an option with a staged path; `reframe` for a smaller cut |
| Time pressure | Do steps 1–3 only, and flag the riskiest assumption to test later |

## Anti-patterns

- Rejecting convention to look clever.
- Reasoning from analogies ("Netflix does it") instead of fundamentals.
- Skipping the compare step.

## Done when

The decision rests on named facts, every kept convention has a stated reason, and the flip point is written down.
