# Plank handoff (2026-12-19)

5.0.0 is the finish line the loop was for: the `plank` you install is written in Plank and needs only clang.

## How it fits together

- `plank.py` builds `compiler/plank.pk`. That copy builds itself, and the second copy writes the IR that ships. `test.py` checks both copies write the same IR.
- `tools/pack.sh` puts that IR and the C runtime in `.dist/plank-VERSION.tar.gz`. `make` builds it with clang. The IR has no triple, so it is the same on every 64-bit machine.
- CI runs the whole suite on plank.py and on the packed plank, on macOS and Linux, and installs the packed one with Homebrew on macOS.
- `tools/release.sh` does all of it again, attaches the tarball to the release and writes the formula.

Edit the C runtime, the built-in types, the help text, the `DOCS` table and the version in `plank.py`, then run `tools/gen-embed.py`; `compiler/embed.pk` is made from it.

## Known gaps

- clang 14 and older do not read the IR.
- The suite runs programs that keep scratch files in `/tmp`, so never run two copies of it at once on one machine.

## Next

Nothing in `roadmap.md` past 5 has started, and nothing there should until something real needs it. The live Anthropic tool turn in `examples/toolfn.pk` still waits on API credit.
