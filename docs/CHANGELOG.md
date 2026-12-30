# Changes

## 3.0.0

The numbers came down. Releases had reached 70.0.0 in a few weeks, so they were reset to 3.0.0 and count like semver from here: a fix is 3.0.1, an addition 3.1.0.

- `plank prove --cert DIR` keeps every question it asked Z3, to be asked again without Plank.
- `plank prove` now follows how long lists are, and the compiler proves promises about its own code, the whole lexer among them.
- Fixed: a `match` used as a value forgot the size of a `u8`, so a contract could be called proved and then fail. One that returned a bool crashed the prover.
- Fixed: a Z3 that ran out of time could stop `plank build --proved`.
- [TRUST.md](TRUST.md) says what a proof takes on trust, [EVAL.md](EVAL.md) how well a model writes proved code.
- The language is stable.

## Before the reset

- 70.0.0 (2026-12-22): one file, any language
- 60.0.0 (2026-12-22): what is proved is not checked again
- 50.0.0 (2026-12-22): Joshua's own tools
- 40.0.0 (2026-12-22): own structs, and a shorter book
- 30.0.0 (2026-12-22): Plank with nothing underneath
- 25.0.0 (2026-12-22): plank write keeps only what is proved
- 20.0.0 (2026-12-22): Plank runs in a page
- 18.0.0 (2026-12-22): loops that prove
- 16.0.0 (2026-12-22): uses, what a function may touch
- 14.0.0 (2026-12-22): plank prove
- 12.0.0 (2026-12-21): traits
- 10.0.0 (2026-12-20): Say it in English
- 9.0.0 (2026-12-20): Locked packages, and how fast it is
- 8.0.0 (2026-12-20): Work on every core
- 7.0.0 (2026-12-20): Plank in your editor
- 6.0.0 (2026-12-20): Every mistake in one run
- 5.0.0 (2026-12-19): Plank, written in Plank
- 4.16.0 (2026-12-19): Every command, in Plank
- 4.15.0 (2026-12-19): Plank tidies its own code
- 4.14.0 (2026-12-19): The Plank in Plank runs your programs
- 4.13.0 (2026-12-19): Functions keep their word
- 4.12.0 (2026-12-18): Plank compiles itself
- 4.11.0 (2026-12-18): Half of Plank compiles itself
- 4.10.0 (2026-12-18): Plank compiles its first programs
- 4.9.0 (2026-11-21): Plank parses Plank
- 4.8.0 (2026-11-21): Plank lexes Plank
- 4.7.0 (2026-11-21): The Plank Book
- 4.6.1 (2026-10-11): Plank scripts intelligence
- 4.6.0 (2026-10-11): Structured answers
- 4.5.0 (2026-10-11): Bounded agent memory
- 4.4.0 (2026-10-11): Turing as a model
- 4.3.0 (2026-10-11): Agents on local models
- 4.2.0 (2026-10-11): tool fn
- 4.1.1 (2026-10-11): Division by zero stops the program
- 4.1.0 (2026-10-11): AI-native Plank: model, prompt, tool, agent
- 4.0.0 (2026-10-02): Plank 4.0
- 3.3.0 (2026-10-02): plank doc
- 3.2.0 (2026-10-02): packages
- 3.1.0 (2026-10-02): Result and ?
- 3.0.0 (2026-10-02): Plank 3.0
- 2.6.0 (2026-10-02): static builds
- 2.5.0 (2026-10-02): dates
- 2.4.0 (2026-10-02): sets
- 2.3.0 (2026-10-02): modules
- 2.2.0 (2026-10-02): deep equality
- 2.1.0 (2026-10-02): files, folders and the clock
- 2.0.0 (2026-10-02): Plank 2.0
- 1.9.0 (2026-10-02): C interop and optional chaining
- 1.8.0 (2026-10-02): tuples and regex
- 1.7.0 (2026-10-02): plank fmt
- 1.6.0 (2026-10-02): REPL and brew install
- 1.5.0 (2026-10-02): loops, match values, list helpers
- 1.4.1 (2026-10-02): inference from a closure's result
- 1.4.0 (2026-10-02): generic structs
- 1.3.0 (2026-10-02): generics
- 1.2.0 (2026-10-01): shell, JSON and HTTP
- 1.1.0 (2026-10-01): garbage collector
- 1.0.0 (2026-10-01): Plank 1.0
- 0.10.0 (2026-10-01): imports and the outside world
- 0.9.0 (2026-10-01): string tools
- 0.8.1 (2026-10-01): QA pass
- 0.8.0 (2026-10-01): closures
- 0.7.0 (2026-10-01): optionals
- 0.6.0 (2026-10-01): enums and match
- 0.5.0 (2026-10-01): dicts
- 0.4.0 (2026-10-01): structs
- 0.3.0 (2026-10-01): lists
- 0.2.1 (2026-10-01): string compare on Linux
- 0.2.0 (2026-10-01): strings that work
- 0.1.1 (2026-09-27): Plank 0.1.1
- 0.1.0 (2026-09-27): Plank 0.1.0
