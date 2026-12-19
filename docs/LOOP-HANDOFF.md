# Plank loop handoff (2026-12-18)

## What the loop is

A `/loop` that takes Plank to 5.0, where the `plank` you install is written in Plank. The plan past that, up to 100, is in `roadmap.md`; the loop stops at 5.0 because nothing after it has a finish line a test can check yet.

## Where things stand

4.12.0: Plank compiles itself. `compiler/plank.pk` builds every program in the repo with the same output and the same error messages as plank.py, and the copy it makes of itself writes the same IR it does. `test.py` checks all of that on macOS and Linux. `compiler/embed.pk` is made from plank.py by `tools/gen-embed.py`; run it after editing the runtime, the built-in types or the version.

4.13.0: `requires`, `ensures` and `old`, in both compilers, and `plank check` in plank.py only.

4.14.0: the native command line does `run` with arguments, `build --static`, `test` and `doc`, and `test.py` gives both compilers the same 23 command lines. The help text and the `DOCS` table reach it through `tools/gen-embed.py`.

4.16.0: `check` and `repl` (`compiler/check.pk`, `compiler/repl.pk`), so the native command line does everything plank.py does.

4.15.0: `fmt` too, in `compiler/fmt.pk`. `test.py` gives both formatters every file in the repo, messed up two ways, and wants the same text back.

## Next, in order

Every command is ported. Next, let `test.py` take the compiler to test as an argument and run the whole suite on the native binary in CI, not just the comparisons. Then the install: Homebrew has no Plank to build Plank with, so check in the IR of the compiler (about 1.6 MB of text) or attach it to the release, and have the formula run clang on it. IR is the same on every 64-bit target, since `codegen.pk` writes no triple.

The whole suite is slow on the iMac, so let CI run it. Read a check's result before pushing: `cmd1; cmd2` pushes past a failure, `cmd1 && cmd2` does not.

Book items sit in `roadmap.md` under "Next". The live Anthropic tool turn in `examples/toolfn.pk` still waits on API credit.

## Restart prompt

```
/loop Take Plank to 5.0, one release per pass, following docs/LOOP-HANDOFF.md: port the next command from plank.py to compiler/, test it against plank.py in test.py, update docs/ARCHITECTURE.md, push, watch CI to green, then tools/release.sh "title" "notes". Stop at 5.0, or when the session passes 85% usage, and rewrite docs/LOOP-HANDOFF.md either way.
```
