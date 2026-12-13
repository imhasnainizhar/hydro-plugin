---
name: rust-analyzer
description: Use rust-analyzer (via an LSP tool) for definitions, references, implementations, types, diagnostics and renames, so Rust navigation and refactors are exact instead of text-search guesses, and read compiler diagnostics systematically for borrow, lifetime, Send/Sync and trait-resolution problems. Use when reading, navigating, refactoring or debugging Rust.
---

# Rust Analyzer

Grep finds text. Rust code is traits, generics and macros. Use the tool that understands them.

## Principles

1. **LSP before grep** for any semantic question: definitions, callers, impls, types.
2. **Diagnostics after every edit,** before `cargo build`.
3. **Rename with the tool,** never with sed across a crate.
4. **Read the whole diagnostic.** rustc tells you both borrows, both types and often the fix.

## Navigation map

| Question | LSP action | Why not grep |
|---|---|---|
| Where is this defined? | go to definition | re-exports, `use` aliases, macros |
| Who calls this? | find references | method calls via traits, generic calls |
| Which types implement this trait? | go to implementation | blanket impls, derive macros |
| What type is this? | hover | inference, closures, iterator chains |
| What does this macro expand to? | expand macro | derived impls are invisible to grep |
| What's in this module? | document/workspace symbols | `mod` trees, `cfg` gating |

Without an LSP tool: `cargo check --message-format=short`, `cargo doc --document-private-items --open`, and `cargo expand` (if installed) for macros.

## Refactor protocol

1. Find all references before changing a signature; list the callers.
2. Use the rename action for renames, then `cargo check --all-targets --all-features`.
3. For moved items, check `pub use` re-exports so public paths don't break.
4. Check the `cfg` variants: code behind features, `#[cfg(test)]` and target-specific code may not be indexed by default. Run with `--all-features`.

## Reading diagnostics

**Borrow errors (E0499, E0502, E0505, E0506):**
- Identify both borrows from the labels: "first borrow here", "second borrow here".
- Options, in order: shorten the first borrow (scope or reorder); split the struct into fields borrowed separately; take ownership temporarily (`std::mem::take`); restructure the data. `clone` last.

**Lifetime errors (E0597, E0716, "does not live long enough"):**
- Find what each lifetime ties together. Temporary dropped too early → bind it to a `let`.
- `'static` required → it's coming from `spawn` or `dyn Trait`; use owned data or `Arc`.

**Send/Sync (future is not `Send`):**
- The note names the value held across `.await`. Typical culprits: `Rc`, `RefCell`, `MutexGuard`. Drop it before the `.await`, or switch to `Arc`/`tokio::sync::Mutex`.

**Trait resolution (E0277, E0599):**
- Check which impl is expected and why it's missing: a missing bound on a generic, the wrong trait in scope (`use` it), or orphan rules.
- Blanket impls can make method resolution surprising; hover to see which impl is chosen.

**Type mismatch (E0308):**
- Read "expected X, found Y"; check `&` versus owned, `Option` wrapping and iterator item types. Hover the intermediate values.

## Memory-safety review checklist

- Every `unsafe` block: is the `SAFETY` claim true for every caller (find references)?
- No aliasing `&mut`; no use after move through raw pointers.
- FFI: ownership and freeing documented on both sides; null and alignment checked.
- `Send`/`Sync` manual impls: justify them or remove them.

## Edge cases

| Situation | Do |
|---|---|
| rust-analyzer shows errors `cargo check` doesn't | Proc-macro or feature mismatch; trust `cargo check`, then configure features |
| Index stale after big changes | Restart the server or rerun `cargo check` |
| Workspace with many crates | Search at the workspace level; references cross crates |
| Generated code (build.rs, bindgen) | Navigate to it, but never edit it; edit the generator |

## Done when

Every semantic question was answered with LSP or compiler output (not grep guesses), and `cargo check --all-targets --all-features` is clean.
