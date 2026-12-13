---
name: unslop
description: Cut AI tells from prose (filler openers and closers, hedges, stock phrases, empty intensifiers, padded lists, formulaic contrasts, decorative formatting) and replace them with plain, specific writing. Applies to docs, PR descriptions, commit messages, reports and chat. Use on any text before it goes to a human, or on "unslop this".
---

# Unslop

Slop is text that could appear in any document on any topic. Specific text could only appear in this one.

## Principles

1. **Say the thing.** Lead with the claim, number or decision.
2. **Specific beats general.** A name, a number, an example or a path in place of an adjective.
3. **Shorter if exact.** Cut words that carry no information, but never cut the precision.
4. **Plain words.** Use the common word unless the technical term is more exact.
5. **Formatting serves scanning,** not decoration.

## Cut

| Pattern | Examples |
|---|---|
| Openers / closers | "Great question", "Certainly!", "I hope this helps", "Let me know if…", "In conclusion" |
| Empty hedges | "it's worth noting", "it's important to", "arguably", "generally speaking", "to some extent" |
| Stock vocabulary | delve, leverage, robust, seamless, utilize, streamline, game-changer, tapestry, realm, landscape, navigate the complexities, unlock, elevate, crucial, pivotal |
| Intensifiers | very, really, incredibly, truly, extremely, highly |
| Formula contrasts | "not just X, but Y", "it's not about X, it's about Y" |
| Padded triplets | three items where the third is filler ("fast, reliable, and scalable") |
| Restating | echoing the question before answering; summarizing what was just said |
| Self-narration | "In this section we will…", "As mentioned above" |
| Decoration | emoji, bold scattered for emphasis, headings on 2-line answers |
| Vague quantities | "many", "various", "a number of", "significantly" without a number |

## Replace with

- the specific claim: "Search takes 2.1s at p95" instead of "search is slow"
- active voice with an actor: "The job retries 3 times" instead of "Retries are performed"
- a concrete example after any abstract statement
- a number with its unit and source

## Procedure

1. Read it once for meaning; write the one-sentence point.
2. Move the point to the top if it isn't there.
3. Strike everything in the Cut table.
4. Find each vague claim and make it specific, or delete it if you can't.
5. Shorten sentences over ~25 words; split ones with two ideas.
6. Read it aloud. Anything that sounds like a press release gets rewritten.

## Specialized rules

- **Commit messages:** imperative mood, the *why* in the body, no "This commit…".
- **PR text:** why-first (`make-pr-baby-like`); no "comprehensive" or "robust".
- **Errors and UI copy:** what happened, then what to do. No blame, no jokes in errors.
- **Reports:** answer first, uncertainty stated once and precisely, not sprinkled as hedges.
- Keep technical hedges that carry information ("untested on Windows").

## Edge cases

| Situation | Do |
|---|---|
| A brand voice requires warmth | Keep warmth in specific words, not stock phrases |
| Legal or compliance text | Don't edit the meaning; flag it for review instead |
| Quoted text from others | Leave quotes intact |
| Translation or non-English text | Apply the same principles in that language's idiom |

## Done when

Every sentence carries information specific to this document, and the point is in the first two lines.
