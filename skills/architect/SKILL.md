---
name: architect
description: Design before code. Sketch domain types, module boundaries, dependency direction, public signatures, error model and seams, walk real scenarios through them, compare alternatives, get agreement, then keep the implementation honest to the sketch. Use for "design this", non-trivial features, new modules, or any work where jumping to code would lock in the wrong shape.
---

# Architect

The shape of the code is decided once, early, and cheaply. Decide it on purpose.

## Principles

1. **Types first.** The domain types define what's possible; make illegal states unrepresentable.
2. **Dependencies point inward.** Domain logic depends on nothing; I/O, UI and frameworks depend on the domain.
3. **Boundaries are contracts.** Each module has a small public surface and hides the rest.
4. **Walk it before you build it.** A scenario traced through the signatures finds the gaps cheaply.
5. **Name the alternative.** If you can't say what you rejected, you didn't design, you defaulted.

## Sketch (no bodies yet)

1. **Domain types:** entities, value objects and state enums from the rules and data model (`model-the-data`).
2. **Module map:** modules, what each owns, and the allowed import directions. Draw it (`draw-it`).
3. **Public signatures:** inputs, outputs and errors for each module's entry points.
4. **Error model:** which errors are expected (returned) versus bugs (thrown or panicking); how errors cross boundaries.
5. **Seams:** where I/O happens (DB, network, clock, filesystem) and how tests substitute it.
6. **State and concurrency:** who owns mutable state; what runs in parallel; idempotency of retried operations.
7. **Scenario walk:** trace the happy path and two failure paths through the signatures. Every step must have a home.
8. **Alternatives:** at least one other shape, and why not.

Present it as code stubs plus a diagram, and get agreement before writing bodies.

## In Scico: the interface contract

Before each BENCHMARK, publish the part of the sketch that Co-Chief may see:

- `scico/interface-contract.md`: for each entry point a rule is observed through, its signature, inputs, outputs, error types, and the rule IDs it serves. Signatures and errors only, no design reasoning, no plan.
- Stub code at the real paths, with bodies that only throw `NotImplemented` (`throw new Error('NotImplemented')`, `todo!()`, `raise NotImplementedError`).

The stubs are TDD's first "smallest code": Co-Chief's tests compile against them and fail on assertions. Changing a published signature later is a contract change: log it, and Co-Chief updates the tests that use it.

## Design rules

- Prefer functions plus data over classes, unless the codebase is OO.
- A module is a reason to change. Two reasons, two modules.
- Public surface as small as possible; export deliberately.
- No layer exists only to forward calls.
- Config and dependencies are injected at the edge, not read deep inside.
- Cross-module data uses domain types, not ORM rows or HTTP DTOs.
- Async boundaries are explicit in signatures.

## During implementation

- If the code wants a different shape, stop, update the sketch, and say why (`recipe-pls`).
- A shortcut import across the module map is a design change, not a convenience.
- After the first vertical slice works, re-check the sketch against reality before you scale out.

## Edge cases

| Situation | Do |
|---|---|
| Small change inside an existing design | Lite mode: signatures plus one scenario walk; skip the diagram |
| Existing codebase has a different style | Fit its architecture unless the user agrees to change it; note the friction |
| Requirements still moving | Design the stable core; keep volatile parts behind one seam |
| Performance-critical path | Add data-flow and allocation notes to the sketch; benchmark the first slice |
| Framework dictates structure | Keep domain logic framework-free; framework files stay thin adapters |
| Two designs equally good | Choose the one that is easier to change later, and log why |

## Anti-patterns

- Interfaces "for testability" with one implementation and no test using them.
- Generic frameworks for a single use case.
- Designing all layers before any slice runs end to end.

## Done when

Types, module map, signatures, errors and seams are agreed; a scenario walk has no gaps; and the implementation matches the sketch, or the sketch was updated with reasons.
