# Plank handoff (2026-12-21)

The loop ran to 10 and is done. 5.0.0: the `plank` you install is written in Plank and needs only clang. 6.0.0: one run shows every mistake. 7.0.0: `plank lsp` and a VS Code extension. 8.0.0: tasks, channels, and dict keys of any type. 9.0.0: `plank lock` and the benchmark page (`bench/run.py`, then `tools/gen-bench.py`). 10.0.0: functions in English and `plank write`. 12.0.0: traits (`trait`, `impl`, `<T: Shape>`). 14.0.0: `plank prove`. 16.0.0: `uses { files }`. 18.0.0: `invariant` and `decreases`. 20.0.0: WebAssembly, and Run buttons on the landing and in the book. 25.0.0: `plank write` keeps only what is proved. 30.0.0: `--bare`. 40.0.0: `own struct`. 50.0.0: Joshua's own tools (the journal's `scripts/lint-posts.pk`, `labs/scripts/progress-svg.pk`) and what they asked for. 60.0.0: `plank build --proved`. 70.0.0: functions in C and other languages, and Markdown files as programs. 80.0.0: the compiler proves promises about itself. 100.0.0: stable. All are in ARCHITECTURE.md.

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

Nothing has to happen. 200 in `ROADMAP.md` (its own backend, so clang is no longer needed) is the next number. `--proved` knows nothing about the lists inside structs, so `self.items[i]` is always checked. An own struct cannot sit in a list, an optional or a task yet. Joshua Tree already runs Plank apps with a compiler of its own (`user/plankc` there); `--bare` is for what sits under them, and nothing there uses it yet. In a page there are no tasks and nothing is freed; `compiler/wasm.pk` is where both would go. `plank prove` stops at methods and generics, and of a list it knows only how long it is, so the parser and the code generator, which are methods over a tree, promise nothing yet; `compiler/prove.pk` is where they go. The roadmap now runs to 100 and 1000 and tags each line with the Claude model for it. `plank write` was tried on a real model through `PLANK_WRITER="claude -p --model claude-haiku-5-5"`; its own call to the Anthropic API has not been, for want of credit. The VS Code extension is a file on the release; the Marketplace needs an account of Joshua's. The live Anthropic tool turn in `examples/toolfn.pk` still waits on API credit.
