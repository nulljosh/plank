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

- **5** compiles itself: `compiler/plank.pk` builds itself twice and the output matches. Needs only clang
- **6** a type checker of its own, before codegen, so one run shows every error instead of the first
- **7** editor support: a language server on that checker, and a VS Code extension
- **8** threads and channels, dict keys of any type
- **9** package versions with a lockfile, and a benchmark page against Python, Ruby, Swift and C
- **10** plain English in a `.pk` file. The model writes Plank, the Plank is saved next to the file and checked in, and builds use the saved copy, so the same source always gives the same program
- **20** runs in a browser (WebAssembly), so the landing and the book run code live
- **30** runs with no OS underneath, enough to write a Joshua Tree app or driver
- **50** Joshua's own tools are written in it
- **100** stable: code from 5.0 still compiles, and the language has stopped changing

How it is built: `plank.py` stays one readable file and becomes the bootstrap after 5.0, fixed but not grown. The Plank compiler is split by job in `compiler/`: lexer, parser, codegen and the command line now, checker at 6.

## 5.0: its own compiler
Proven 2026-11-20: Apple `cc` compiles Plank's `plank emit` IR plus the C runtime with output identical to plank.py's build (fib, closures, structs, enums, optionals, collections, results), and recursive enums work, so an AST fits in Plank. A compiler written in Plank only has to print IR text and call `cc`: no Python, uv or llvmlite.
- [ ] 5.0 the native `plank`: `check` and `repl` ported to `compiler/` (`run`, `build`, `test`, `fmt` and `doc` are done, 4.15), then Homebrew builds it from source with a checked-in copy of its own IR, so the only dependency is clang. The fixed point itself is done (4.12) and `test.py` checks it
- After 5.0: threads, channels, any-key dicts, fmt comments inside expressions, freestanding target

## Ingested 2026-11-16
- [ ] (Note "Plank") Make the color more of a clrs.cc brown (https://clrs.cc), not red or burgundy.
- [ ] (Plank) Next steps? /loop to the next major semver.

## Ingested 2026-11-23

- [ ] **Plank**: Add graphs gifs etc to book
  - Add benchmarks if we don’t have them
  - Or work on benchmarks

## Ingested 2026-12-07
- [ ] V10 should be an AI native language: you can just write in native English. All languages supported, and you can write in between languages. One .pl file can compile from markdown, C, Swift, whatever it analyzes in the document, even English instructions. Needs a crazy parser with its own compiler, which it has. "Will be a crazy project but it's a cool idea."
