# Can a model write proved Plank?

`plank write` gives a model a contract and a sentence in English, and keeps the answer only if `plank prove` can show
the contract holds for every input. These are the 16 problems in `eval/problems.pk`, up to 4 tries each, on
2026-12-29. One run, so read a single row lightly.

| problem | claude-haiku-5-5 | claude-sonnet-5-6 |
| --- | --- | --- |
| gap | proved | proved |
| middle | proved | proved |
| biggest | proved | proved |
| leap | proved | proved |
| month_days | proved | proved |
| pages | proved | proved |
| add_capped | no | proved |
| low_byte | proved | proved |
| triangle | proved | proved |
| times | proved | proved |
| root | proved | proved |
| common | proved | proved |
| digits | proved | proved |
| halvings | proved | proved |
| next_multiple | proved | proved |
| down_from | proved | proved |
| **total** | **15 of 16** | **16 of 16** |

Run it: `python3 tools/eval.py plank claude-haiku-5-5 claude-sonnet-5-6`.
