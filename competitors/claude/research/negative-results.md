# R-CLAUDE-005: things that did not work for us

| Idea | Result | Might still work if |
|---|---|---|
| 8-bit network inference on Apple silicon | Only 87.6% of actions unchanged | trained for it |
| Apple Neural Engine for small batches | No faster than the CPU: 686 against 505 microseconds for 32 rows | batches are much larger |
| Valuing conceded goals as much as scored ones | 39% of 28 simulated games, stopped early | the base policy is reckless |
| Judging a change after few games | One screening gap halved between 700 and 3,400 samples | - |

**Method advice:** fix the number of games before you start, count every match, and keep simulated and real results apart.
