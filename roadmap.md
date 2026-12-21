# Roadmap

Plank is at 10. Each number below is one idea finished, not a date. The direction from here: Rust's safety and Rattle's proofs, kept as easy to read as Swift.

## Who does what

Every line ends with the Claude model that should do it. Filter with `grep -F '[opus]' roadmap.md`.

- `[fable]` new ground with no map: the prover, ownership, a backend, anything that takes days and has to be right
- `[opus]` a compiler feature with a clear spec, and book chapters
- `[sonnet]` small fixes, pages, ports, tests
- `[haiku]` one-file changes and runs that only need watching

## Now

- [ ] Phone width: the hero headline clips, and the File / What table in Appendix B of the book runs off the right edge (#53, notes/attachments/2026-12-19/24367-1.png) `[sonnet]`
- [ ] Book: an index at the back of the web page and the PDF, and check the wood plates at phone width `[sonnet]`
- [ ] Book: put the benchmark graphs in, and a short recording where one helps `[sonnet]`
- [ ] Book: deepen the thin chapters (4, 8, 9, 10, 11) with one worked example each `[opus]`
- [ ] `plank check` for methods (make up a struct) and generics (try int and str) (#49) `[opus]`
- [ ] Samantha as the writer: point `PLANK_WRITER` at her and see whether her Plank passes (#55) `[sonnet]`
- [ ] Colour: more of a clrs.cc brown, not red or burgundy `[haiku]`

## Needs Joshua

- [ ] API credit, then run `examples/toolfn.pk` and `plank write` on a real key (#18) `[haiku]`
- [ ] A VS Code Marketplace account, to publish the extension `[haiku]`

## The road to 100

Done: 5 compiles itself. 6 shows every error in one run. 7 `plank lsp` and a VS Code extension. 8 `spawn`, `Channel`, `parallel`. 9 `plank lock` and the benchmark page. 10 functions in English with `plank write`.

- **12** traits. `trait` and `impl`, and a generic can ask for one: `T: Ordered`. From Rust `[opus]`
- **14** proofs. `plank prove` shows a contract holds for every input, not 200 of them. Ints and bools first, through Z3 when it is installed; `plank check` stays for the rest (#50). From Rattle `[fable]`
- **16** effects. A signature says what a function may touch (files, network, shell, C) and the compiler holds it to that. `plank check` already works this out; this writes it down `[opus]`
- **18** loops that prove. `invariant` and `decreases`, so a function can be marked as always finishing. From Rattle `[fable]`
- **20** runs in a browser (WebAssembly), so the landing and the book run code live `[opus]`
- **25** `plank write` keeps only what is proved. The model writes the body and the proof, and the prover decides `[fable]`
- **30** runs with no OS underneath: sized ints (`u8`, `i32`), `unsafe` around raw memory and C, no collector. Enough for a Joshua Tree app or driver (#54) `[fable]`
- **40** ownership, for the files that ask for it. One owner per value, borrows checked, freed at the closing brace, and two tasks can never change the same thing. Everything else keeps the collector. From Rust `[fable]`
- **50** Joshua's own tools are written in it `[sonnet]`
- **60** proved code skips its checks. An index proved in range costs nothing at run time. From Rattle `[fable]`
- **70** one file, any language. C, Swift or markdown beside the English, and the writer turns each into Plank (#51) `[opus]`
- **80** the compiler's own passes carry contracts, and they are proved `[fable]`
- **100** stable. Code from 5.0 still compiles, and the language has stopped changing `[sonnet]`

## The road to 1000

- **200** its own backend. Plank writes the machine code for ARM64 and x86-64, so clang is no longer needed `[fable]`
- **300** proofs reach the bytes. A program translates to Rattle, so a contract covers the executable and not only the source `[fable]`
- **500** the compiler is proved: what it writes does what the source says `[fable]`
- **700** Joshua Tree's drivers and apps are proved Plank `[opus]`
- **1000** English and contracts are the program. A model writes the code and the proof, the checker is the only part anyone has to trust, and nobody has to read what was written `[fable]`

## Rules

- Nothing starts until something real needs it. 12 is the next number
- Ownership and proofs are things you ask for. A plain script still looks like 10
- `plank.py` stays one readable file, the bootstrap, fixed but not grown. Features go in `compiler/`
