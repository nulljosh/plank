# What you are trusting

`plank prove` says `ok` when Z3 finds no arguments that break a contract. This page says what has to be right for that to mean what you think. The idea of writing it down is from [Rattle's threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md), which covers far more: it proves the machine code. Plank proves things about the source.

## What `ok` says

For every argument that meets `requires`: each `ensures` holds, everything called gets what it `requires`, nothing divides by zero, no `assert` fails and no `throw` is reached. When it says `it finishes on`, that is only for the runs that end.

It says nothing about running out of memory or stack, how long it takes, or what reaches a file or the network. A contract can also say less than it seems to. Read the contracts; that is the part nobody can check for you.

## Taken on trust

- **The reading of your code.** `compiler/prove.pk` turns a function into questions for Z3. If it reads a line differently from how it runs, the proof is about another program. Nobody has proved it right.
- **The compiler and runtime.** The proof is about the source. `codegen.pk`, the C runtime, clang and the machine are believed to do what the source says.
- **Z3.** `--cert` keeps the questions so you can ask them again, with another version of Z3 too.
- **C.** What an `extern fn` returns can be anything of its type, but that it changes nothing it was not given is believed, and so is its type.

## Where proofs stop

Methods, generics and floats are skipped. Of a list or a string only the length is followed. An index that is not proved is still checked as the program runs. A function with a contract is known to its callers by that contract alone.

`plank check` is not a proof. It is 200 tries.

## Found something `ok` that breaks?

That is a bug, and the most serious kind. Please open an issue with the program.
