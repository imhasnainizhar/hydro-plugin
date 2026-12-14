---
name: rust-bestie
description: Rust standards and rust-analyzer workflow. Use when reading or editing .rs files.
paths: ["**/*.rs", "**/Cargo.toml"]
---

# Rust bestie

Let the compiler prove what tests can only sample. Use the language server for meaning, grep only for text.

## Rules

| Area | Do | Not |
|---|---|---|
| Borrowing | `&str`, `&[T]`, `&T` in parameters; take ownership only when you keep the value; `Cow` when you usually borrow | `.clone()` to silence the borrow checker. Shorten the borrow, split the struct or reorder first |
| Lifetimes | rely on elision; name them for what they tie (`'src`, `'conn`) | self-referential structs. Use indices, an arena, or split owner from view |
| Types | enums with data, newtypes (`UserId(Uuid)`), typestate builders; `#[non_exhaustive]` on public types that may grow; `From`/`TryFrom` for conversions | `bool` flags that encode state |
| Errors | libraries: `thiserror` enum, one variant per case a caller handles. Apps: `anyhow` with `.context(...)`. `?` to propagate; `#[must_use]` on results and builders | `unwrap`/`expect` on recoverable paths; panics for input errors |
| Unsafe | smallest block behind a safe API, `// SAFETY:` for each invariant, `# Safety` docs on `unsafe fn`, Miri on the path, FFI frees on one side only | unsafe to dodge the borrow checker |
| Async | channels or ownership transfer; short critical sections; `spawn_blocking` for blocking work; bound concurrency; know which futures are cancel-safe in `select!` | a `std::sync::MutexGuard` held across `.await`; blocking the runtime |
| Speed | measure first (criterion, flamegraph); `Vec::with_capacity`; iterators; allocate at the edges | `lto` tuning without a benchmark |

## Navigation: ask the server

| Question | Action |
|---|---|
| Where is it defined / who calls it / who implements this trait | go to definition / references / implementation |
| What type is this, what does the macro expand to | hover / expand macro |
| What is in this module | document symbols |

Rename with the rename action, never `sed`. Before changing a signature, list its callers. Check `--all-features` and `#[cfg(test)]` variants: they may not be indexed. Without an LSP tool: `cargo check --message-format=short`, `cargo expand`.

## When the compiler objects

| Error | Read it as | Fix order |
|---|---|---|
| E0499 E0502 E0505 E0506 | two borrows named in the labels | shorten the first; split fields; `mem::take`; restructure; clone last |
| E0597 E0716, "does not live long enough" | what each lifetime ties together | bind the temporary to a `let`; owned data or `Arc` where `'static` is required |
| future is not `Send` | the note names the value held across `.await` (`Rc`, `RefCell`, guard) | drop it before the await, or `Arc` / `tokio::sync::Mutex` |
| E0277 E0599 | which impl is expected and why it is missing | add the bound, `use` the trait, check orphan rules |
| E0308 | expected X, found Y | `&` versus owned, `Option` wrapping, iterator item type |

## Cases

| Situation | Do |
|---|---|
| Graph or tree fights the borrow checker | arena plus indices, or `slotmap` |
| Shared mutation, single thread | `Rc<RefCell<T>>`, sparingly |
| Overflow risk | `checked_*` / `saturating_*`, or a wider type |
| Bytes versus text | `String` only for valid UTF-8; `Vec<u8>`, `OsString`, `PathBuf` otherwise |
| rust-analyzer disagrees with `cargo check` | trust `cargo check`; fix features or proc-macros |
| Generated code (`build.rs`, bindgen) | read it, never edit it; edit the generator |

Done when `cargo fmt`, `cargo clippy --all-targets --all-features -- -D warnings` and the tests pass, no new `unwrap` sits on a recoverable path, and every `unsafe` has a true `SAFETY` comment.
