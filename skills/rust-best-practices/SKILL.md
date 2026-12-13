---
name: rust-best-practices
description: Rust standards for agents covering ownership and borrowing, lifetimes, memory safety and unsafe code, error handling, type-driven design, traits and generics, async and concurrency, performance and tooling, with the edge cases that commonly go wrong. Use when writing, reviewing or refactoring Rust.
---

# Rust Best Practices

Let the compiler prove what tests can only sample.

## Ownership and borrowing

- Borrow in parameters: `&str` over `&String`, `&[T]` over `&Vec<T>`, `&T` over `T` unless you store or consume the value.
- Take ownership when the function keeps the value; let the caller decide to clone.
- **Don't `.clone()` to silence the borrow checker.** Restructure first: shorten the borrow, split the struct, or reorder statements. Clone when sharing is the real semantics.
- `Cow<'_, str>` when a function usually borrows but sometimes must allocate.
- Return owned values from constructors; return borrows from getters.

## Lifetimes

- Let elision work; add explicit lifetimes only when the compiler asks.
- Name lifetimes after what they tie together (`'src`, `'conn`), not `'a` everywhere in complex code.
- A `'static` requirement usually comes from `thread::spawn`, `tokio::spawn` or `Box<dyn Trait>`: use `Arc`, scoped threads (`std::thread::scope`) or owned data.
- Avoid self-referential structs: use indices, arenas, or split the owner from the view.
- Structs holding references are views; keep them short-lived.

## Types and design

- Make illegal states unrepresentable: enums with data, newtypes (`struct UserId(Uuid)`), typestate builders.
- `#[non_exhaustive]` on public enums and structs that may grow.
- Implement standard traits where they make sense: `Debug` always, `Clone`/`PartialEq`/`Eq`/`Hash`/`Default` when meaningful, `Display` for user-facing types.
- `From`/`TryFrom` for conversions; `AsRef`/`Borrow` for flexible inputs.
- Prefer generics (`impl Trait`) for static dispatch; use `dyn Trait` for heterogeneous collections or to cut compile time.

## Errors

- Libraries: an error enum with `thiserror`, one variant per failure the caller may handle.
- Applications: `anyhow`/`eyre` with `.context("what we were doing")` at each layer.
- No `unwrap()`/`expect()` on recoverable paths. `expect("invariant: …")` only for true invariants.
- Propagate with `?`. `#[must_use]` on results and builders that should not be ignored.
- Panics are for bugs, not for input errors.

## Unsafe

- Avoid it. If required: the smallest block, wrapped in a safe API, with a `// SAFETY:` comment stating why each invariant holds.
- `unsafe fn` documents its preconditions in a `# Safety` doc section.
- Run Miri on unsafe paths (`cargo +nightly miri test`).
- FFI: own allocations on one side only; document who frees what.

## Async and concurrency

- Prefer message passing (channels) or ownership transfer over shared mutable state.
- `Arc<Mutex<T>>`: short critical sections; never hold a `std::sync::MutexGuard` across `.await` (use `tokio::sync::Mutex` if you must).
- Never block the async runtime: use `spawn_blocking` for CPU-heavy or blocking I/O.
- Cancellation safety: know which futures are safe to drop in `select!`.
- Bound concurrency (`buffer_unordered(n)`, a semaphore).

## Performance

- Measure first (criterion, `cargo flamegraph`).
- `Vec::with_capacity` when the size is known; avoid allocating in hot loops; iterators over indexing.
- `&str`/slices through pipelines; allocate at the edges.
- Release profile tuning (`lto`, `codegen-units = 1`) only with benchmark evidence.

## Tooling

`cargo fmt`, `cargo clippy --all-targets -- -D warnings`, `cargo test`, `cargo doc` without warnings on public items. Use `rust-analyzer` for navigation and diagnostics.

## Edge cases

| Situation | Do |
|---|---|
| Borrow checker fights a graph or tree | Arena plus indices (`Vec<Node>`, `usize` IDs), or `slotmap` |
| Need shared mutation in single-thread code | `Rc<RefCell<T>>`, sparingly; a `RefCell` panic is a design smell |
| Future is not `Send` | Find the `Rc`, `RefCell` or guard held across `.await` |
| Integer overflow risk | `checked_*`/`saturating_*`, or a wider type; debug panics, release wraps |
| String vs bytes | `String` only for valid UTF-8; `Vec<u8>`/`OsString`/`PathBuf` otherwise |

## Done when

fmt, clippy (`-D warnings`) and tests pass; no new `unwrap` on recoverable paths; every `unsafe` has a valid `SAFETY` comment.
