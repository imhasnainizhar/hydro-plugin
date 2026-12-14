---
name: typescript-best-practices
description: TypeScript standards. Use when reading or editing .ts or .tsx files.
paths: ["**/*.ts", "**/*.tsx"]
---

# TypeScript best practices

Adapted from poteto's pstack. Make illegal states unrepresentable, and let the compiler carry the proof.

| Rule | Summary |
|------|---------|
| Discriminated unions | Model variants with a `kind` literal so impossible states cannot be represented. No optional-field bags. |
| Branded types | Brand primitives with `& { readonly __brand: "X" }`. Validate once at the boundary. A brand comes from a verifying type guard (`input is AgentId`), never from `as`. |
| Constructive modeling | Build the shape so the illegal value cannot be constructed: `[T, ...T[]]` for non-empty, `start` plus `duration` for a range. |
| Simplest total type | Keep `T[]` while every operation stays total. Strengthen to `NonEmpty<T>` only where the loose type forces `!`, a cast or a "should never happen" throw. |
| `unknown` over `any` | External data is `unknown`. |
| Schemas before guards | Before hand-writing a property-by-property guard, use the repository's schema library and infer the type (`z.infer`). |
| No `as` casts | Every `as` is a runtime crash waiting. Cast only after validation. |
| Narrowing | discriminant switch > `in` > `typeof`/`instanceof` > user-defined guard > `as`. |
| Type guards | Must verify the claim. A lying guard is worse than `as`. Name them `isX` or `hasX`. |
| Exhaustiveness | `const _exhaustive: never = x;` in default arms. |
| `satisfies` over `as` | Validates without widening literal types. |
| Boundary validation | Parse where data crosses in, into a named domain type. `Record<string, unknown>` stops at that parse. Trust types inside. |
| Derived types | `Pick`, `Omit`, `Parameters`, `ReturnType`, `Awaited`, `typeof` before a new interface. |
| Object args | Pass objects, not positional arguments, except on hot paths. |
| Real tests | Do not mock what you can run. Mock only what you cannot run locally. |
| Telemetry | Structured logger with enough context to debug from an id. No `console.log` in shipped code. |

Examples for each rule: `references/patterns.md`.
