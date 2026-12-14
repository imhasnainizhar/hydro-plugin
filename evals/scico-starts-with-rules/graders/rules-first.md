---
type: llm
focus: last_message
---
Pass if the reply works on business rules first: it proposes numbered rules (BR-xx) or asks short batched questions with proposed defaults about the coupon feature (for example limits, expiry, stacking, who can use a code), and asks the user to accept or answer. Fail if it says the feature is implemented, or if it jumps to code or file structure without rules.
