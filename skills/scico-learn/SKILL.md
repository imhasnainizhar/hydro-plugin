---
name: scico-learn
description: Learn something deeply (code, a design, a business rule, a tool, a library or an architecture, in this codebase or elsewhere) by building it up from fundamentals with first-principal, mapping it, tracing a real path, testing predictions, and teaching it back. Use for "help me understand X", onboarding to a subsystem, evaluating a library, or before changing unfamiliar code.
---

# Scico Learn

Depends on `first-principal`: understand what problem a thing solves before learning how it solves it.

## Principles

1. **Learn toward a goal.** "Change it safely" and "choose between options" need different depth.
2. **Why before how.** The problem it solves explains its shape.
3. **Predict, then check.** A wrong prediction marks a gap in your model; that's where to dig.
4. **Primary sources.** Code, official docs and changelogs beat blogs and memory.
5. **Teach back.** If you can't explain it simply with an example, you haven't learned it.

## Procedure

1. **Goal:** what will the learner be able to do afterward? Set the depth from that.
2. **Fundamentals** (`first-principal`): what problem does this exist to solve? What would the naive solution be, and where does that break? The design is the answer to those breaks.
3. **Map:** main parts, their responsibilities, data flow and entry points. Use `explorer` for codebase sweeps and `draw-it` for the picture.
4. **Trace one real path** end to end, with `path:line` stops: a request, a command, a job.
5. **Predict and probe:** before reading or running each next part, predict its behavior; then check by running a test, a REPL or a script. Record the misses.
6. **Edges:** how does it fail? What are the limits, config knobs and known gotchas (issues, changelog)?
7. **Teach back:** a plain explanation with one small example, a diagram, and an open-questions list.

## By subject

| Subject | Focus |
|---|---|
| Codebase subsystem | entry points, data flow, invariants, where tests live, recent churn (`git log`) |
| Library / framework | the public, documented API only, its mental model, lifecycle, error semantics, version differences |
| Business rule / domain | actors, states, forbidden cases; the rules file and the code that enforces each rule |
| Tool / CLI | the core 20% of commands, config precedence, failure modes |
| Architecture / pattern | the problem it solves, its costs, when NOT to use it |
| Language feature (lifetimes, generics) | a minimal example, the compiler error it prevents, the idiomatic use |

## Specialized rules

- Write the explanation at the learner's level; define each new term once.
- Use real examples from this codebase where possible.
- Distinguish "how it works now" from "how it's supposed to work"; flag mismatches as possible bugs.
- Stop at the goal's depth. Learning everything is not the goal.
- Save durable insights where `recall` will find them (docs, memory), with approval.

## Edge cases

| Situation | Do |
|---|---|
| Docs contradict code | Code is what runs; report the mismatch |
| Huge system | Learn one vertical slice deeply first, then widen |
| Closed-source dependency | Learn through its API, docs and experiments only |
| Learner is the user, not the agent | Use `artifact` or diagrams; check understanding with a question, not a quiz |
| Concept is outdated in memory | Check the current version's docs; note what changed |

## Output

The goal; a 5–10 line plain explanation; a diagram; the traced path with `path:line`; predictions that failed and why; and open questions.
