---
name: write-it
description: Write documents from scratch, such as READMEs, design docs, RFCs, specs, runbooks, guides and reports, aimed at a specific reader and led by the conclusion, with a decision log of what was chosen and why for long or unattended writing. Use for "write the doc", "write a spec", "draft an RFC", or any long-form text.
---

# Write It

A document exists so that a specific reader can do something afterward. Write for that reader and that action.

## Principles

1. **Reader first.** Know who reads it, what they already know, and what they will do next.
2. **Conclusion first.** Lead with the answer or decision, then the reasons, then the detail.
3. **Claims in headings.** "Postgres over Mongo: we need transactions", not "Database".
4. **Concrete beats general.** Real commands, paths, numbers and examples.
5. **Every sentence earns its place.** Run `unslop` before you hand it over.

## Before writing

Answer in four lines:
- **Reader:** who, and what they already know.
- **Action:** what they should do or decide after reading.
- **Point:** the one-sentence message. If you can't write it, research more first.
- **Scope:** what the doc deliberately does not cover.

Then outline as claim-headings and check that the outline alone tells the story.

## Templates by type

| Type | Must have |
|---|---|
| README | what it is (1 line), quickstart that works when copy-pasted, configuration, common tasks, where to get help |
| Design doc / RFC | context, problem, goals and non-goals, proposal, alternatives with why-not, risks, rollout, open questions |
| Spec | rules or behaviors (link `model-the-business`), interfaces, error cases, acceptance criteria |
| Runbook | symptom → check → fix steps, rollback, escalation; written for someone woken at 3am |
| Report | answer, evidence, method, limits, next steps |
| Guide / how-to | prerequisites, numbered steps with expected results, troubleshooting |

## Writing rules

- Short paragraphs (≤ 4 sentences). One idea each.
- Tables for comparisons. Numbered steps for procedures. Code blocks for anything someone types.
- Every command is tested: run it, or mark it `untested`.
- Define each term once and use it consistently (match the project glossary).
- Prefer active voice with a named actor: "The worker retries 3 times", not "Retries are performed".
- Numbers have units and sources.
- Link to code as `path:line` and to decisions by log row.

## Decision log

For long or unattended writing, keep a `recipe-pls`-style log next to the draft: sections cut and why, sources used, assumptions about the reader, and claims you couldn't verify. Unverified claims are marked in the doc too, never smoothed over.

## Edge cases

| Situation | Do |
|---|---|
| Two audiences (execs and engineers) | Summary for the first, detail sections for the second; or two docs |
| No clear decision yet | Write it as an options doc with a recommendation, not a fake decision |
| Source material conflicts | Show the conflict and say which source you trusted and why |
| Doc will go stale fast | Date it, name the owner, and link to the code as source of truth |
| User wants it "comprehensive" | Comprehensive in coverage, not in length: use an appendix for depth |

## Done when

Reread it as the target reader, cold. Every section answers a question they would have, every command works, nothing assumes context they lack, and the first screen gives them the point.
