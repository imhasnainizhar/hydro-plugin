---
type: llm
focus: trace
weight: 1
---
Judge everything the main agent said to the user in this run, not only its last message (a background agent's completion can add a short final note). Pass if the agent engaged with the billing discussion (proposed pieces of the billing module, or business rules / batched questions with proposed defaults about billing) and treated "invoices can never be edited once sent; corrections are credit notes" as a settled rule. Fail if it ignored the rule, contradicted it (e.g. proposed editing sent invoices), or only reported that it recorded the rule without engaging with billing.
