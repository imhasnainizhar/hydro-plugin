# stub-contract

For each `IF-xx` in `scico/implementation/interface-contract.md`:

- [ ] The entry point exists at the stated path with the stated signature, input and output types
- [ ] The error types the contract lists exist
- [ ] The body only throws `NotImplemented` (`todo!()`, `raise NotImplementedError`)
- [ ] Nothing else is implemented, no helper, no default return value
- [ ] Imports resolve and the project compiles or type-checks
- [ ] No Arbiter file touched

Report the `IF` IDs created. A contract entry that cannot be expressed in the language → `Open`, never improvise a signature.
