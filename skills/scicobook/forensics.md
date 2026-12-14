# forensics

Reconstruct **what happened and who or what caused it**: a regression's history, a vanished setting, an outage timeline, "why is this like this". Read-only. For finding a bug's fix use `interrogate`.

Evidence first, story second. Build the table, then the story from it.

| # | Time or commit | Source (log, `git blame`, PR, deploy, config) | What it shows | Certainty |
|---|---|---|---|---|
| 1 | | | | seen / inferred |

Rules:
1. Every row cites a source you opened (`path:line`, commit, log line). No source, no row.
2. Mark each row **seen** or **inferred**. A story that rests on an inferred row says so.
3. Follow the chain both ways: what changed before the symptom, and what stayed the same.
4. Do not change, restore or clean anything. Note what is missing (rotated logs, squashed history) as a gap.
5. Secrets in logs are never copied; refer to them by name.

Write the full table and the timeline to `.scico/forensics/<topic>.md`. Return at most 12 lines: the one-sentence answer, the three strongest rows, the gaps, the file path.
