---
name: draw-it
description: Produce architecture, flow, sequence, state, ER or deployment diagrams from code or a description, choosing the right diagram type, sourcing it from reality, keeping it legible, and rendering it in chat as Mermaid, with an available diagram tool, or as eraser.io code for diagrams the user will keep editing. Use for "draw", "diagram", "visualize the architecture", or alongside architect, model-the-data and hydro-learn.
---

# Draw It

A diagram answers one question at a glance. If it needs a paragraph to explain it, it's two diagrams.

## Principles

1. **One question per diagram.** "What talks to what?", "what happens when?" and "what states exist?" each get their own picture.
2. **Sourced from reality.** Diagrams of code come from the code, with `path:line` for key nodes.
3. **Legible over complete.** Keep it to about 12 nodes. Split rather than cram.
4. **Every edge says something.** Label edges with a verb or the data passed.

## Pick the type

| Question | Diagram | Mermaid |
|---|---|---|
| What are the parts and dependencies? | architecture / component | `flowchart LR` |
| What happens in order between actors? | sequence | `sequenceDiagram` |
| What states and transitions exist? | state | `stateDiagram-v2` |
| How is data structured? | ER | `erDiagram` |
| How does a process branch? | flowchart | `flowchart TD` |
| Where does it run? | deployment | `flowchart` with subgraphs per environment |
| What depends on what (modules/packages)? | dependency graph | `flowchart` |

## Procedure

1. Write the question the diagram answers.
2. Gather nodes and edges from the source: code (`explorer`), rules (`model-the-business`), data model (`model-the-data`).
3. Choose the type and the direction (LR for flows, TD for hierarchies).
4. Draft it; cut nodes that don't serve the question; group with subgraphs.
5. Render it (below).
6. Add 3 lines underneath: what it shows, what it leaves out, and its source (paths or docs).

## Rendering

- **Default:** a Mermaid block in chat.
- **Diagram tool available** (FigJam, an artifact/widget tool): use it for diagrams the user will present or share.
- **Architecture the user will keep and edit:** suggest **eraser.io** (diagram-as-code), and provide the Eraser DSL, or Mermaid that Eraser imports, ready to paste.

## Style rules

- Consistent shapes: services as rectangles, datastores as cylinders (`[(DB)]`), external systems marked as such.
- Names match the code or the glossary exactly.
- Show direction of data or control, not both on one edge.
- Sequence diagrams: include the failure path as an `alt` block when the question is about errors.
- State diagrams: every transition is labeled with its trigger; mark terminal states.

## Edge cases

| Situation | Do |
|---|---|
| System too large | Level 1: context (≤ 8 boxes); level 2: one diagram per container |
| Code and docs disagree | Draw the code; note the docs drift |
| Cycles in a dependency graph | Highlight them; they are usually findings |
| Mermaid syntax error | Quote labels with special characters (`A["label (x)"]`); avoid reserved words like `end` as IDs |
| User wants an image file | Render with the available tool, or give Mermaid plus how to export |

## Done when

The diagram answers its question at a glance, matches the source, and carries its 3-line caption.
