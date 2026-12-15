---
name: data-of-the-game
description: Model the data for the rulebook: entities, relations, constraints, indexes and safe migrations.
---

# Data of the game

The board and the pieces. Start from the rulebook (`rules-of-the-game`), never from tables: **the schema is where a rule becomes impossible to break.** Output goes to `scico/implementation/data-model.md`, which is implementation, not a rule: it cites the rule IDs each entity and constraint serves and never restates a rule. Tables and columns belong here and never in `scico/business/`. Layout and checks: `technical-writing/references/project-docs.md`.

## Walk the rulebook

1. **Pieces (entities).** For each noun: identity (natural or surrogate key), owner, lifecycle, mutable or append-only.
2. **Positions (relations).** Cardinality, ownership versus reference, on-delete behavior (cascade, restrict, set null, soft delete).
3. **Rules to constraints.** Give every rule a home: `NOT NULL`, `UNIQUE`, `CHECK`, foreign keys, enums, exclusion constraints, partial unique indexes. What the database cannot enforce becomes a type plus an Arbiter test; say which.
4. **Game states.** Replace boolean clusters (`is_paid`, `is_shipped`, `is_cancelled`) with one `status` plus timestamps, or a table per state when fields differ by state.
5. **Plays (access patterns).** List the 5–10 real queries with filters and sorts; index for those only. Note hot rows and write contention.
6. **Draw the board:** a Mermaid ER diagram.
7. **Plan the move to it:** a migration (below).

## Field notes

| Topic | Do |
|---|---|
| Money | integer minor units plus a currency column, or `DECIMAL(p,s)`; never floats |
| Time | UTC `timestamptz`; keep the user's zone separately when a rule depends on local time; a date with no time is `date` |
| IDs | opaque at the boundary (UUIDv7 or ULID); never sequential where enumeration is a risk |
| Soft delete | only when a rule needs recovery or audit; every unique index then needs a partial index |
| Multi-tenant | tenant ID on every owned table, in every unique index and every query; consider row-level security |
| History | an append-only event table or temporal columns when a rule needs history |
| Denormalizing | only for a named query, with a rule for keeping it in sync |
| JSON columns | schemaless data only, never for fields you filter, join or constrain |

## Moving pieces safely: expand, migrate, contract

1. **Expand:** add nullable or defaulted columns and tables; old code still works.
2. **Migrate:** dual-write, then backfill in idempotent, resumable batches.
3. **Contract:** switch reads, and drop the old columns in a later release.

Every step is reversible. Never rename or drop a column in the release that stops using it. On big tables build indexes concurrently and avoid rewriting defaults. A scico-agent runs this with the `migration` scicobook task.

## When the board disagrees

| Situation | Do |
|---|---|
| Two rules imply different uniqueness | Raise a rule conflict; never pick silently |
| An entity with many optional fields | Probably several entities or states: split |
| "Belongs to anything" association | Separate foreign keys with a CHECK that exactly one is set |
| Counters under contention | Separate counter rows, or derive the count |
| An outside system owns the truth | Store a reference and a sync time; never treat the copy as the source |
| No database yet | Model it anyway; choose storage after the access patterns |

Deliver: an entity table (entity, fields, constraints, rule IDs enforced), the ER diagram, the top queries with their indexes, the migration steps, and the list of rules enforced outside the database.
