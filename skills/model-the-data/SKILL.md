---
name: model-the-data
description: Model business data and the database from the business rules, covering entities, identity, relations, ownership, lifecycles, constraints, indexes, access patterns and migration plans, with illegal states made unrepresentable. Use when planning a feature that stores data, designing or reviewing a schema, or changing tables.
---

# Model the Data

Start from the rules (`model-the-business`), never from tables. The schema is where rules become impossible to break.

## Principles

1. **Constraints over code.** Any rule the database can enforce, it enforces.
2. **Illegal states unrepresentable.** If a combination of columns is invalid, the shape should not allow it.
3. **Identity is a decision.** Decide what makes two records the same before choosing keys.
4. **Access patterns drive indexes.** Index for real queries, not for every column.
5. **Every change is a migration plan,** not just a new schema.

## Procedure

1. **Entities.** For each noun in the rules: its identity (natural key versus surrogate), owner, lifecycle states, and whether it is mutable or append-only.
2. **Relations.** Cardinality, ownership versus reference, and on-delete behavior (cascade, restrict, set null, soft delete).
3. **Rules → constraints.** Map every rule:
   - `NOT NULL`, `UNIQUE`, `CHECK`, foreign keys, enums or lookup tables, exclusion constraints, partial unique indexes
   - what can't live in the DB → types plus Co-Chief tests (note which)
4. **State modeling.** Replace boolean clusters (`is_paid`, `is_shipped`, `is_cancelled`) with one `status` enum plus timestamps, or separate tables per state when fields differ by state.
5. **Access patterns.** List the top 5–10 queries with their filters and sorts, then index for them. Note hot rows and write contention.
6. **Draw it** (`draw-it`, ER diagram).
7. **Migration plan.**

## Specialized rules

- **Money:** integer minor units plus a currency column, or `DECIMAL(p,s)`. Never floats.
- **Time:** store UTC (`timestamptz`). Keep the user's timezone separately when rules depend on local time. Dates without times are `date`, not midnight timestamps.
- **IDs:** opaque at the boundary (UUIDv7/ULID for sortable). Never expose sequential IDs where enumeration is a risk.
- **Soft delete:** only when a rule requires recovery or audit. Every unique index must then account for deleted rows (partial index).
- **Multi-tenant:** tenant ID on every tenant-owned table, in every unique index, and in every query. Consider row-level security.
- **Audit and history:** append-only event table or temporal columns when rules require history; never overwrite what must be auditable.
- **Denormalization:** only with a named query it serves and a rule for keeping it in sync.
- **JSON columns:** for truly schemaless data only; never for fields you filter, join or constrain.

## Migrations: expand → migrate → contract

1. **Expand:** add new columns or tables, nullable or with defaults. Old code still works.
2. **Migrate:** dual-write, then backfill in batches. Backfills are idempotent and resumable.
3. **Contract:** switch reads, then drop the old columns in a later release.

Each step is reversible. Never rename or drop a column in the same release that stops using it. On big tables, build indexes concurrently and avoid table-rewriting defaults.

## Edge cases

| Situation | Do |
|---|---|
| Two rules imply different uniqueness | Raise it as a rule conflict; don't pick silently |
| Entity with many optional fields | Probably several entities or states; split them |
| Polymorphic association ("belongs to anything") | Prefer separate FKs with a CHECK that exactly one is set |
| Counters under contention | Separate counter rows, or derive the count by query |
| External system owns the truth | Store a reference plus a sync timestamp; never treat the copy as the source |
| No database yet | Still model it; choose storage after the access patterns are known |

## Deliverable

An entity table (entity | fields | constraints | rule IDs enforced), an ER diagram, the top queries with their indexes, the migration steps, and a list of rules enforced outside the DB.
