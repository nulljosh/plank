# Plank loop handoff (2026-12-18)

## What the loop is

A `/loop` that takes Plank to 5.0, where it compiles itself. The plan past that, up to 100, is in `roadmap.md`; the loop stops at 5.0 because nothing after it has a finish line a test can check yet.

## Where things stand

4.11.0: `compiler/codegen.pk` compiles 30 of the repo's 61 programs and they run exactly like plank.py's builds, under GC stress too, and 41 of the 59 error messages match. `CAN` in `test.py` is the list; the test fails if a program starts working and is not added. `types.pk` reads type names, the start of the checker for 6.

## Next, in order

4.12: generic functions, generic structs and enums, imports and `import as`, the prelude types (`Json`, `Set`, `Result`, their Plank source is in plank.py), `extern fn`, `tool fn`, and the built-ins in `unported()`. Then the 5.0 fixed point, which also needs the C runtime in a place the native `plank` can read. `codegen.pk` follows plank.py's `Codegen` method by method, so port by reading the matching `s_`, `e_` or `b_` method.

The quick check while porting: build `compiler/plank.pk`, then run `emit` on the program and link it with clang and the runtime, the way `self_run` in `test.py` does. The whole suite is slow on the iMac, so let CI run it.

Book items sit in `roadmap.md` under "Next". The live Anthropic tool turn in `examples/toolfn.pk` still waits on API credit.

## Restart prompt

```
/loop Take Plank to 5.0, one release per pass, following docs/LOOP-HANDOFF.md: port the next piece of plank.py's Codegen to compiler/codegen.pk, grow CAN in test.py, update docs/ARCHITECTURE.md, push, watch CI to green, then tools/release.sh "title" "notes". Stop at 5.0, or when the session passes 85% usage, and rewrite docs/LOOP-HANDOFF.md either way.
```
