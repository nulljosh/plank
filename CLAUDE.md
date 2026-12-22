# plank

Small compiled language, written in itself. Public repo `nulljosh/plank`, landing at plank.jaybulb.com, Homebrew tap `nulljosh/homebrew-tap` (formula `plank-lang`; core brew already has an unrelated `plank`).

- Two compilers, same behaviour. `compiler/*.pk` is what people install; `plank.py` (one Python file on llvmlite) builds the first copy and is the one to read. A fix to one goes in the other in the same commit, and `test.py` fails if they differ. Keep `plank.py` one file
- New feature = example in `examples/` with a `.out`, a paragraph in `docs/SPEC.md`, a row in `docs/COMPARE.md`, a note in `docs/ARCHITECTURE.md`, usually a `tests/*.pk` with asserts, all in the same commit. Then `plank run tools/gen-demo.pk` so the landing shows it
- `python3 test.py` before pushing: every example, app and test, 30 error messages, the REPL, `plank fmt --check`, and all of it again with the collector firing every 4KB. CI runs the same on macOS and Ubuntu
- Release with `tools/release.sh "title" "notes"`: it runs the suite, tags, publishes the GitHub release, bumps the tap formula and deploys the landing, and refuses on a red suite. Never hand-roll that chain
- The book (`book/*.md`) is the human-readable docs; a feature that changes how people write Plank gets a paragraph there too, then `plank run tools/gen-book.pk`. Every program in it is compiled and diffed by `test.py`. SPEC.md is its appendix, so editing it also needs a regen. Style is No Starch: `> **Note**` boxes, a `> **Try it yourself**` at each chapter end, numbered figures from `book/art/*.svg`
- Every `.pk` in the repo is formatted; run `./plank fmt` after editing one
- Changed the runtime in `plank.py`? `python3 tools/gen-live.py` makes the one for pages again, and `test.py` fails until it has
- The language is finished since 100: a program from 5.0 or later has to run and print the same. `stays` in `test.py` runs them all, and `tests/native/old_words.pk` uses every newer word as a plain name
- No em dashes anywhere

## What is next

The road to 10 is done. `docs/ROADMAP.md` runs to 100 and 1000, toward Rust's safety and Rattle's proofs, and tags every line with the model for it (`[fable]`, `[opus]`, `[sonnet]`, `[haiku]`). 100 (stable) is done and 200 (its own backend) is the next number; nothing starts until something real needs it. `docs/LOOP-HANDOFF.md` has the state. From 6 on, features go in `compiler/` only; `plank.py` is the bootstrap and only has to build it.
