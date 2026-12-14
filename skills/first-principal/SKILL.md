---
name: first-principal
description: First-principles thinking: strip a problem to its facts, rebuild the minimum solution, keep a convention only where it pays.
---

# First principal

Know *why* you do it, then follow convention on purpose or break it on purpose. If the rebuild equals the convention, that is a success: you now know why.

**1. State the problem with no solution in it.** "Users must see order status within seconds of a change", not "we need WebSockets".

**2. List the facts.** Business rules that apply (BR IDs), hard limits (latency, volume, money, law, hardware, team, budget), data facts (size, shape, rate of change, owner). Get the **numbers**; without them this is opinion. No numbers → estimate with ranges and mark the decision sensitive to them.

**3. Audit the assumptions of the usual approach.**

| Assumption | Who decided it, and why | Does the reason hold here? | Keep / drop / test |
|---|---|---|---|

A mandated convention (company standard, compliance) is a fact, not an assumption.

**4. Rebuild** the smallest solution from the facts and the surviving assumptions alone.

**5. Compare** with the conventional one on complexity, cost, risk, familiarity, tooling and reversibility. An unfamiliar design carries a real team cost: count it.

**6. Decide, and write the flip point:** the single assumption that, if wrong, changes the decision. Log it in `recipe-pls`.

Ask along the way: what would this look like if it were easy? Is this complexity serving a requirement or a fear? Which costs are real and which are habit?

Never rebuild infrastructure where the convention encodes hard-won safety (crypto, auth protocols, databases, consensus). A big rewrite suggested by the rebuild is an option with a staged path, or a job for `reframe`. Under time pressure do steps 1–3 and flag the riskiest assumption to test later. Never reject convention to look clever, reason from "Netflix does it", or skip the compare step.
