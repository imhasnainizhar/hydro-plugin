---
name: what-did-we-done
description: Summarize what a session, branch or period shipped, as a short status update.
---

Adapted from poteto's pstack `what-did-i-get-done`.

1. Resolve the time window (or the session or branch) to concrete dates.
2. Read the commits in it, excluding merge commits. In a Scico session, which often ends uncommitted, read the working-tree diff (`git diff` against the base), `.scico/result.md`, the decision log and `.scico/findings.md` instead.
3. Write the most important shipped changes as one short, information-dense update: behavior and architecture changes first; skip cosmetic ones (formatting, imports, minor renames); do not guess at intent.
4. State the real date range, what was verified, and what is still open or red.

Output: one summary, the date range, and 2–5 bullets for the major changes only.
