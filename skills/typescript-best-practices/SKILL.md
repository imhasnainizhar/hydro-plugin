---
name: typescript-best-practices
description: TypeScript standards for agents covering compiler strictness, modeling with discriminated unions and branded types, boundary validation, error handling, async correctness, modules, immutability, React specifics and tooling, each with the edge cases that commonly go wrong. Use when writing, reviewing or refactoring TypeScript or JavaScript.
---

# TypeScript Best Practices

Let the type system carry the rules, so the compiler catches what reviews miss.

## Compiler

- `strict: true`, plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride` and `noFallthroughCasesInSwitch` where the project allows.
- `tsc --noEmit` passes with zero errors before work is done. No new `@ts-ignore`; `@ts-expect-error` only with a reason.

## Types

- **No `any`.** Use `unknown` at boundaries and narrow it. No non-null `!` outside tests.
- **Discriminated unions for states:** `{ status: 'loading' } | { status: 'error'; error: E } | { status: 'ok'; data: T }`. Never optional-field soup.
- **Exhaustiveness:** `switch` on the tag with `default: assertNever(x)`.
- **Branded types** for IDs and units: `type UserId = string & { readonly __brand: 'UserId' }`, constructed only by a validating function.
- **`satisfies`** to check literals without widening; **`as const`** for literal tuples and maps.
- **Infer locals; annotate exported signatures** (params and return types).
- **`type` vs `interface`:** follow the project; otherwise `type` for unions and compositions, `interface` for extendable object contracts.
- **Avoid enums** unless the codebase uses them: prefer `as const` objects plus union types.
- **Readonly** by default for inputs: `readonly T[]`, `Readonly<T>`.

## Boundaries

- Validate all external data (HTTP bodies, env, storage, `JSON.parse`, postMessage) with a schema (zod/valibot/the project's choice), and derive types from the schema (`z.infer`).
- Parse, don't validate: return a typed value, not a boolean.
- Env vars are parsed once at startup into a typed config object.

## Errors

- Throw `Error` subclasses with a `cause`; never throw strings or plain objects.
- Expected failures (validation, not-found) → return a `Result` union if the project uses one; bugs → throw.
- `catch (e)` gives `unknown`: narrow it with `instanceof` before use.
- Never swallow errors silently; handle them, or rethrow with context.

## Async

- **No floating promises:** `await`, return, or explicitly `void` them, with the lint rule on.
- `Promise.all` for independent work; `Promise.allSettled` when partial failure is acceptable.
- Bound concurrency for large fan-outs (p-limit or a chunked loop).
- `AbortSignal` for cancellable work; pass it through.
- No `async` in `forEach`; use `for…of` or `Promise.all(map)`.

## Modules and style

- ESM, named exports; default exports only where a framework requires them.
- No barrel files that create cycles or defeat tree-shaking.
- `const` by default; no `var`; immutable updates for shared state.
- Small pure functions; classes only when the codebase is class-based or state plus behavior truly belong together.
- Dates: never parse ambiguous strings with `new Date(str)`; use ISO 8601 or a date library; store UTC.
- Money: integer minor units or a decimal library, never `number` floats for arithmetic.

## React (when present)

- State that can be derived is computed, not stored.
- Effects only for syncing with external systems; not for data transformations.
- Keys are stable IDs, never array indexes for dynamic lists.
- Server/client boundaries explicit (`'use client'` only where needed).

## Edge cases

| Situation | Do |
|---|---|
| Third-party lib has bad or no types | Write a typed adapter or a `.d.ts` for the parts you use |
| `JSON.parse` result | It's `unknown`; validate it with a schema |
| Indexing arrays/records | With `noUncheckedIndexedAccess`, handle `undefined` explicitly |
| Optional vs `undefined` | Distinguish "missing" from "set to undefined" only if the API needs it |
| Overloaded function needed | Prefer a union param or separate functions |

## Done when

`tsc`, lint, format and tests pass; no new `any`, `!` or ignores; external data is validated at the edge.
