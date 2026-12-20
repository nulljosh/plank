# Plank handoff (2026-12-19)

The loop now runs to 10. 5.0.0: the `plank` you install is written in Plank and needs only clang. 6.0.0: one run shows every mistake. 7.0.0: `plank lsp` and a VS Code extension. Both are in ARCHITECTURE.md.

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

8: threads and channels, and dict keys of any type. Then 9 and 10 in `roadmap.md`. The VS Code extension is a file on the release; the Marketplace needs an account of Joshua's. The live Anthropic tool turn in `examples/toolfn.pk` still waits on API credit.

## Restart prompt

```
/loop towards version 10.
```
