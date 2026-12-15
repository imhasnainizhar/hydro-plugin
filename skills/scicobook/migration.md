# migration

Order matters. Stop at the first gate that fails.

1. **Plan** from `scico/implementation/data-model.md`: old shape → new shape, in additive steps (add, backfill, switch, drop).
2. **Gate 1: reversible?** Write the down-migration, or state why none exists. Irreversible data loss → `SKIPPED: needs human approval`.
3. **Gate 2: dry run** on a copy or an empty database. Never first on real data.
4. **Gate 3: data.** Row counts and checksums before and after; constraints hold.
5. **Gate 4: code.** Old code works against the new schema during the switch; the affected tests pass.
6. The `drop` step is a separate change after the switch has soaked. Do not combine.

Report each gate with its evidence.
