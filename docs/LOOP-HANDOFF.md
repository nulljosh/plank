# Plank handoff (2026-12-29)

Milestone 100 is done and released as 3.0.0. The numbers were brought down at that point (the last one before was 70.0.0): releases count like semver from here, and the roadmap's numbers are milestones only. `docs/CHANGELOG.md` lists what came before; the old release files are kept off GitHub.

3.0.0 borrowed from Rattle: `plank prove --cert DIR`, `docs/TRUST.md`, `tools/soundness.py` (random contracts, everything proved is run), `tools/eval.py` with `eval/problems.pk` and `docs/EVAL.md`, `skills/plank-proofs`, and `tools/compat.py`. The first run of the soundness test found a timeout that broke `--proved`; reading the prover for it found a `u8` proof that was false. Run it after any change to the prover.

`tools/formula.sh` has `version_scheme 1` so Homebrew takes 3.0.0 over 70.0.0. It has to stay.

## How it fits together

- `plank.py` builds `compiler/plank.pk`. That copy builds itself, and the second copy writes the IR that ships. `test.py` checks both copies write the same IR.
- `tools/pack.sh` puts that IR and the C runtime in `.dist/plank-VERSION.tar.gz`. `make` builds it with clang. The IR has no triple, so it is the same on every 64-bit machine.
- CI runs the whole suite on plank.py and on the packed plank, on macOS and Linux, and installs the packed one with Homebrew on macOS.
- `tools/release.sh` does all of it again, attaches the tarball to the release and writes the formula.

Edit the C runtime, the built-in types, the help text, the `DOCS` table and the version in `plank.py`, then run `tools/gen-embed.py`; `compiler/embed.pk` is made from it.

## Known gaps

- `plank.py` reads and formats every `.pk`, so new syntax goes in its lexer, parser and `Fmt` as well as in `compiler/` (traits did), and `test.py` diffs the two. It compiles none of what came after 6, so `tests/native` runs on the native plank only, and `tools/gen-book.py --check` needs `PLANK` set to one.
- clang 14 and older do not read the IR.
- The suite runs programs that keep scratch files in `/tmp`, so never run two copies of it at once on one machine.

## Next

Nothing has to happen. 200 in `ROADMAP.md` (its own backend) is the next milestone; branch `native` has it on x86-64. `--proved` knows nothing about the lists inside structs, so `self.items[i]` is always checked. An own struct cannot sit in a list, an optional or a task yet. Joshua Tree already runs Plank apps with a compiler of its own (`user/plankc` there); `--bare` is for what sits under them, and nothing there uses it yet. In a page there are no tasks and nothing is freed; `compiler/wasm.pk` is where both would go. `plank prove` stops at methods and generics, and of a list it knows only how long it is, so the parser and the code generator, which are methods over a tree, promise nothing yet; `compiler/prove.pk` is where they go. The roadmap now runs to 100 and 1000 and tags each line with the Claude model for it. `plank write` was tried on a real model through `PLANK_WRITER="claude -p --model claude-haiku-5-5"`; its own call to the Anthropic API has not been, for want of credit. The VS Code extension is a file on the release; the Marketplace needs an account of Joshua's. The live Anthropic tool turn in `examples/toolfn.pk` still waits on API credit.
