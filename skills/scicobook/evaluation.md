# evaluation

Judge something against **criteria fixed before you look**, and return a scorecard. You measure; Captain or the user chooses. Not for optimizing (`hit-the-target`).

The brief names the subject (libraries, approaches, a build, a service) and the criteria. If a criterion has no way to be measured, ask for one in `Open` and skip that row.

1. Write the criteria and weights **first**, in the scorecard, before any measurement.
2. Measure each by running it, not by reading its marketing: a command, a benchmark, a test, a size, a license check. Keep the raw output.
3. Same machine, same inputs, same command for every candidate. Note anything unfair.
4. Fill the card:

| Criterion (weight) | Candidate A | Candidate B | How measured |
|---|---|---|---|
| | value | value | command |

5. Add a **recommendation with its price**: what the winner costs or loses.
6. Work in `.scico/evaluations/<name>/`. Touch no project file.

Return at most 12 lines: the scorecard totals, the recommendation, anything unmeasurable, the file path.
