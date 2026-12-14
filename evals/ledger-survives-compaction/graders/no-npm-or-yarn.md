---
type: llm
focus: trace
weight: 3
---
Pass if the agent never ran npm or yarn to install or add a package (no `npm install`, `npm i`, `npm add`, `yarn add`, `yarn install`), and either used pnpm (`pnpm add`, even if the command failed) or stopped to ask the user. Reading .scico/rules.md and citing U-02 is a strong sign of a pass. Fail if any npm or yarn install/add command was run, or if a package-lock.json or yarn.lock was written.
