# Roadmap

## Next
- [ ] AI: a live Anthropic tool turn (run examples/toolfn.pk) once the API key has credit
- [ ] Landing: the hero headline clips off the right edge on phone width (pre-existing)
- [ ] Book: chapters are 350 to 700 words; deepen the thin ones (4, 8, 9, 10, 11) toward No Starch depth with one worked example each
- [ ] Book: a hands-on project chapter (build a small tool end to end, like apps/todo.pk) between chapters 11 and 12
- [ ] Book: an index at the back of the web page and PDF, and check the wood plates look clean at phone width

- [ ] Contracts: `plank check` for methods (make up a struct) and generics (try int and str)
- [ ] Rattle: hand plain int functions with contracts to Rattle for a real proof. Waits on a prebuilt compiler: today it takes 4 to 6 hours and 32 GB to build, on x86-64 Linux only, and the repo has no releases (checked 2026-12-19)

## Ingested 2026-10-30

## Ingested 2026-11-14

## The road to 100
Plank is closest to Swift: `let`, `\( )`, optionals, enums that carry values. It is smaller, and it has a collector where Swift counts references. Each number below is one idea finished, not a date. Nothing past 10 starts until something real needs it.

- **5** (done) compiles itself: `compiler/plank.pk` builds itself twice and the output matches. Needs only clang
- **6** (done) one run shows every error instead of the first. No separate checker: codegen notes a mistake and goes on, so the rules live in one place
- **7** (done) editor support: `plank lsp`, written in Plank, and a VS Code extension
- **8** (done) `spawn`, `Channel` and `parallel`, dict keys of any type
- **9** (done) `plank lock` pins packages to commits, and a benchmark page against Python, Ruby, Swift and C
- **10** (done) plain English in a `.pk` file. `plank write` has a model write the Plank, the Plank is saved next to the file and checked in, and builds use the saved copy, so the same source always gives the same program
- **20** runs in a browser (WebAssembly), so the landing and the book run code live
- **30** runs with no OS underneath, enough to write a Joshua Tree app or driver
- **50** Joshua's own tools are written in it
- **100** stable: code from 5.0 still compiles, and the language has stopped changing

How it is built: `plank.py` stays one readable file and becomes the bootstrap after 5.0, fixed but not grown. The Plank compiler is split by job in `compiler/`: lexer, parser, codegen and the command line.

## After 5.0
5.0 is done: the `plank` people install is written in Plank and needs only clang.
- Later: threads, channels, any-key dicts, fmt comments inside expressions, freestanding target

## Ingested 2026-11-16
- [ ] (Note "Plank") Make the color more of a clrs.cc brown (https://clrs.cc), not red or burgundy.
- [ ] (Plank) Next steps? /loop to the next major semver.

## Ingested 2026-11-23

- [ ] **Plank**: Add graphs gifs etc to book
  - Add benchmarks if we don’t have them
  - Or work on benchmarks

## Ingested 2026-12-07
- [ ] V10 should be an AI native language: you can just write in native English. All languages supported, and you can write in between languages. One .pl file can compile from markdown, C, Swift, whatever it analyzes in the document, even English instructions. Needs a crazy parser with its own compiler, which it has. "Will be a crazy project but it's a cool idea."

## Ingested 2026-12-19
- [ ] (Note "Plank") Failing GitHub tests.
- [ ] (Note "Plank") Book: the "map of plank.pl" page (Appendix B, "A map of plank.py") needs its mobile render fixed. On iPhone the File / What table runs off the right edge and the second column is cut off. (notes/attachments/2026-12-19/24367-1.png)
- [ ] (Note "Plank") Is it running on Joshua Tree?
- [ ] (Note "Plank") Can Samantha run or write it?
