# Roadmap

Plank is at 80. These numbers are milestones, not versions: releases were renumbered to 3.0.0 at milestone 100. Each number below is one idea finished, not a date. The direction from here: Rust's safety and Rattle's proofs, kept as easy to read as Swift.

## Who does what

Every line ends with the Claude model that should do it. Filter with `grep -F '[opus]' docs/ROADMAP.md`.

- `[fable]` new ground with no map: the prover, ownership, a backend, anything that takes days and has to be right
- `[opus]` a compiler feature with a clear spec, and book chapters
- `[sonnet]` small fixes, pages, ports, tests
- `[haiku]` one-file changes and runs that only need watching

## Now

- [ ] Phone width: the hero headline clips `[sonnet]`
- [ ] Book: an index at the back of the web page and the PDF, and check the wood plates at phone width `[sonnet]`
- [ ] Book: put the benchmark graphs in, and a short recording where one helps `[sonnet]`
- [ ] Samantha as the writer: point `PLANK_WRITER` at her and see whether her Plank passes (#55) `[sonnet]`
- [ ] Colour: more of a clrs.cc brown, not red or burgundy `[haiku]`

## Needs Joshua

- [ ] API credit, then run `plank run examples/toolfn.pk --live` and `plank write` on a real key (#18) `[haiku]`
- [ ] A VS Code Marketplace account, to publish the extension `[haiku]`

## The road to 100

Done: 5 compiles itself. 6 shows every error in one run. 7 `plank lsp` and a VS Code extension. 8 `spawn`, `Channel`, `parallel`. 9 `plank lock` and the benchmark page. 10 functions in English with `plank write`. 12 traits: `trait`, `impl` and `<T: Shape>`. 14 `plank prove`, for ints and bools. 16 `uses { files }`: what a function may touch. 18 `invariant` and `decreases`: loops that prove. 20 runs in a page: `plank build x.pk -o x.wasm`, and the landing and the book run code live. 25 `plank write` keeps only what is proved. 30 `--bare`: no OS and no runtime, sized ints, bits, and raw memory inside `unsafe`. 40 `own struct`: one owner, borrows checked, dropped at the closing brace. 50 Joshua's own tools: the journal's linter and the commit graphs, and the constants, `+` on lists, `warn`, `char` and `code` they asked for. 60 `plank build --proved`: an index that is proved to be in range, and an invariant that is proved, cost nothing at run time, and an `ensures` costs next to nothing anywhere. 70 one file, any language: a function's body can be C, Python, Swift or Markdown, `plank write` turns it into Plank and compares it with the C, and a Markdown file is a program. 80 the compiler proves promises about itself: the whole lexer, the numbers in a wasm file, and where a line is. `plank prove` follows how long lists are for that.

What 81 to 99 borrow from [Rattle](https://github.com/anthropics/rattle): say what is trusted, leave evidence someone else can check, and measure it.

- **84** what `plank prove` trusts, and its known holes, written down in `docs/TRUST.md` `[opus]`
- **88** certificates: `plank prove --cert DIR` keeps every question it asked Z3, so anyone can ask them again without Plank `[opus]`
- **92** the prover is tested against the compiler: random contracts, and nothing it calls proved ever breaks when run `[fable]`
- **96** how well a model writes proved Plank: a fixed set of problems, a score per model, and a skill that teaches it `[sonnet]`
- **100** stable, released as 3.0.0. Old code still compiles, and the language has stopped changing `[sonnet]`

## The road to 1000

- **200** its own backend. Plank writes the machine code for ARM64 and x86-64, so clang is no longer needed `[fable]`
- **300** proofs reach the bytes. A program translates to Rattle, so a contract covers the executable and not only the source `[fable]`
- **500** the compiler is proved: what it writes does what the source says `[fable]`
- **700** Joshua Tree's drivers and apps are proved Plank `[opus]`
- **1000** English and contracts are the program. A model writes the code and the proof, the checker is the only part anyone has to trust, and nobody has to read what was written `[fable]`

## Rules

- Nothing starts until something real needs it. 100 is the next number
- Ownership and proofs are things you ask for. A plain script still looks like 10
- `plank.py` stays one readable file, the bootstrap, fixed but not grown. Features go in `compiler/`
