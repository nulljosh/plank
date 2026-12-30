# Architecture

There are two compilers that do the same job. `plank.py` is the first, one file, and the one to read. `compiler/` is Plank written in Plank, and the one people install. `test.py` keeps them the same.

| File | What it does |
|---|---|
| `plank.py` | The compiler. `lex` turns source into tokens (`string_end` and `unescape` handle strings and `\(...)` interpolation), `Parser` builds the AST (dataclasses near the top), `Codegen` walks the AST once and emits LLVM IR through llvmlite, `optimize` runs the O2 pipeline, `build` links the object with `cc`. `extern fn` registers a `Sig` whose LLVM function carries the C name itself, with bools widened to C `int` at the call; a link failure naming an unknown symbol is turned into a plain error. `RESULT_SRC` is `Result<T>` and `attempt` written in Plank; generic enums instantiate like generic structs through `instantiate_enum`, and `Result.ok(5)` infers `T` from the value or, for `Result.err`, from the function's return type. `r?` is one branch: an err returns from the function, an ok yields its value. `SET_SRC` is `Set<T>` written in Plank, a generic struct over a `[T: bool]` dict, spliced in when a program mentions `Set`; `in`, `for` and `len` on a set call its methods. `JSON_SRC` is the `Json` enum written in Plank, parsed in front of every program; `json_reader` emits the parser for it in IR against a cursor the runtime keeps. `RUNTIME` is a C string, compiled next to every program, holding what libc does not: joining strings, counting characters, number to text and back, reading a line, string tools (split, join, trim, replace, slices, all counting UTF-8 characters), `popen` for `run`, curl for `http`, a JSON lexer, `stat`, `opendir`, `strftime` and `strptime` for the file, clock and date builtins, POSIX `regcomp` with a one-pattern cache for `matches`, `captures`, `find_all` and `replace_all`, growing lists, a stable merge sort that calls back into compiled code, and dicts: insertion-ordered entry arrays under an open-addressing index, keys stored as 8 bytes (an int or a string pointer). Every list is one C struct of length, capacity and bytes; the compiler knows the element type, the runtime only its size. Bounds checks are inline IR, so the hot path never calls out. `main` is the CLI. |
| `plank` | Symlink to `plank.py` so `./plank file.pk` works. The `uv run --script` shebang installs llvmlite on first use. |
| `examples/lib/*.pk` | Files that get imported, plainly or as a module. |
| `examples/*.pk` | One program per feature: hello, fib, fizzbuzz, primes, sqrt, strings, text, lists, structs, dicts, enums, optionals, closures, textkit, world, errors, scripting, generics, containers, collections, tuples, interop, loops. Each has a `.out` with its expected output. |
| `apps/*.pk` | Seven real programs: a tool-using agent loop that talks to Ollama over HTTP and JSON, a calculator with its own parser, a to-do CLI that saves to a file, word frequency, a budget ledger, a maze solver, Game of Life. Each has a `.out`; `test.py` runs them like the examples and the landing shows their output. |
| `tests/*.pk` | The language testing itself: strings, lists, dicts, types, control. Each is a Plank program full of `assert` that prints `ok`. |
| `list_helper` in `plank.py` | first, last, index_of, insert, remove_at, reverse, sum, min, max on lists, mostly inline IR; min and max sort a copy and take an end. |
| `contracted` in `plank.py` | Turns `requires` and `ensures` into plain statements just before a body is compiled. A `requires` is an `if` with a `throw` in its `else`. With an `ensures`, the body becomes a closure called on the spot, so every `return` lands in `result`. `old(x)` is a hidden `let` named after the expression. `compiler/codegen.pk` has the same function. |
| `plank check` | `check_file` writes a Plank program: yours with `main` renamed, a maker for each parameter type, and a loop per function. A method's loop makes up a `self` too, and a generic function gets a loop for int and one for str, each compiled on its own first to see whether the body takes that type. It builds that once and runs it once per function, so a crash or a hang costs one function. `PLANK_SEED` fixes the random numbers, so the answer does not change from run to run. `goes_outside` walks the calls by name and refuses anything that can reach a file, the shell or the network. |
| `plank prove` | `compiler/prove.pk`, below. |
| `plank fmt` | `Fmt` prints the AST back out in the layout the examples use: two-space indent, one-line `if` and `match` arms where the source had them, lists and calls spread over lines where the source did. Comments are kept by the lexer with their line numbers and put back by line; a blank line survives where the source had one. `test.py` runs `plank fmt --check` over the repo, and `fmt` refuses any file it cannot format twice to the same text. |
| `plank doc` | `DOCS` in `plank.py` holds one signature and one line per built-in; `test.py` checks the table names exactly the built-ins the compiler has. |
| `plank repl` | Keeps the definitions and statements typed so far, rebuilds and reruns the whole program after each entry, and prints only the output past what was shown before. A bare expression is tried as `print(...)` first. A line that fails to compile or run is dropped. |
| `tools/pack.sh`, `tools/formula.sh` | `pack.sh` makes `plank-VERSION.tar.gz`: the compiler as LLVM IR, written by a copy of the compiler that the compiler built, and the C runtime. `make` turns the two into a binary with clang. `formula.sh` prints the Homebrew formula for it, and `release.sh` puts that in the tap. |
| `plank test [dir]` | Built into the CLI: compiles every `.pk` in the folder and passes it when it exits 0 printing `ok`. `test.py` is the repo's own suite; `plank test` is for programs written in Plank. |
| `test.py` | Compiles every example, diffs the output, and runs every `tests/*.pk`, checks 27 error messages at compile time and run time, then runs everything again with the collector firing every 4KB. CI runs it on macOS and Ubuntu. `python3 test.py PLANK` puts another plank through the same suite; CI does that with the packed one, and installs it with Homebrew. |
| `docs/SPEC.md` | The language reference. |
| `docs/HACKERS-AND-PAINTERS.md` | Paul Graham's book summarized, and the eight design rules Plank takes from it. |
| `docs/LOOP-HANDOFF.md` | Where the build loop stands and the prompt that restarts it. |
| `docs/COMPARE.md` | The scorecard against Python, Ruby and Swift. The roadmap works down it. |
| `site/index.html`, `site/icon.svg`, `wrangler.toml` | The landing page at plank.jaybulb.com, deployed as Cloudflare static assets. Drifting-plank canvas, hero, and a demo window that plays the real examples. |
| `compiler/*.pk`, `plank tokens` | The compiler written in Plank, which is what people install. `lexer.pk` and `parser.pk` are ports of `lex` and `Parser`; the tree is one generic `Ast` struct (kind, line, children) in the shape of plank.py's dataclasses. `loader.pk` gathers the imports and packages, gives a module's names their prefix, and adds `Json`, `Set` and `Result` when they are used. `types.pk` reads types, which are text, as in plank.py. `codegen.pk` is `Codegen`. `fmt.pk` is `Fmt`; the tree remembers where braces closed and the lexer hands over the comments, and neither shows in `plank ast`. `build.pk` gets from a file to a binary, `check.pk` and `repl.pk` are the commands by those names, and the shell reads the repl's lines, since `input` cannot tell an empty line from the end. `plank.pk` is the command line, with every command plank.py has, and they behave exactly the same, and `run` hands the terminal to the program through C's `system`. It writes LLVM IR as text with `ptr` for every pointer, so it needs clang 15 or newer. `embed.pk` holds the C runtime and the types written in Plank; `tools/gen-embed.py` copies them out of plank.py, and `test.py` fails if it is stale. Four things differ from plank.py. Structs, tuples and enums are rows of 8-byte words, so there are no LLVM struct types to name. A closure is compiled once, not twice: its first line is text written last, when the first `return` has already said what it returns. Generics copy nothing: `Frame` holds the function being written and its `binds` say that `T` is `int`, or that `Point` is `shapes.Point` inside a module, and every type read from the tree goes through them. The JSON reader is Plank calling the runtime through `extern fn`, not IR. `plank.pk` is the command line: `tokens`, `ast`, `emit` and `build`. `test.py` diffs tokens and trees over every `.pk` in the repo, then builds and runs every program, under GC stress too, checks its error messages against the same list plank.py has to pass, and last has it compile itself and checks that the copy writes the same IR. |
| `book/*.md`, `tools/gen-book.py`, `site/book/` | The Plank Book, in plain Markdown. `gen-book.py` turns them into one page with highlighted code at `/book/`; it also prints `docs/SPEC.md` as Appendix A, so the book never drifts from the docs, and inlines the diagrams in `book/art/`. `--pdf` prints `site/book/plank-book.pdf` (7 x 9.25 in, gitignored) through headless Chrome; `release.sh` makes it before deploying. `--check` compiles every ```plank block with a `fn main`, diffs it against the ```output block under it, runs `plank fmt --check` on it, and fails if the page is stale. `test.py` runs the check. |
| `tools/gen-demo.py`, `site/demo.js` | The generator reads every example, its `.out`, and `plank emit` output into `demo.js`. `test.py` fails if `demo.js` is stale, so the landing can never show output the compiler did not produce. |
| `docs/ROADMAP.md`, `docs/MONEY.md`, `CLAUDE.md` | What is next, what it earns (nothing, on purpose), and notes for the agent. |

## Every mistake in one run

Only `compiler/` does this; `plank.py` stops at the first. There is no second pass: `codegen.pk` checks types as it writes, so it notes a mistake and goes on.

- `stmt` catches what a statement throws, puts the scopes and loops back as they were, and calls `carry_on`, which declares what the statement would have and still looks inside its blocks.
- A name whose own line is broken has the type `?`. Reading it throws an empty message, which `wrong` does not note.
- A function or type that did not compile goes in `broken`, and `follows` drops any complaint that names one.
- In the parser, `program_past` steps over a piece that does not parse, to the next line that starts another.
- `report` in `build.pk` sorts what was noted, drops repeats and stops at 20.

## Tasks

A task is a thread that shares nothing, so there is no lock in a Plank program and one in the runtime.

- Every task has its own heap and collector: the struct `my` in the runtime. Nobody stops for another's collection.
- `copy.<type>`, written by the compiler for each type that needs it, copies a value and all it reaches. Closures carry the copier for their variables as a third word.
- `pk_pack` points the heap at an empty one while that runs. What comes out is a parcel, and whoever receives it adds its blocks to their own table, so a message is copied once. A task's result stays in its parcel and each `wait()` copies it, so anyone can wait twice.
- `pk_lock` guards the queues, the sleepers and the count of tasks. Going to sleep checks whether everybody now is, with nothing to wake them; then `main` is woken with an error.
- A channel is a block of kind `PK_HANDLE` that points at something counted. The collector lets go of it when the handle dies.
- A program with no tasks is built with `PK_ALONE`, which makes all of it plain statics, at no cost.

A dict whose keys are not plain gets a row of four functions for its key type: `hash`, `eq`, `copy` and `show`.

## Traits

A trait is gone by the time code is written: its methods have become ordinary methods of each type.

- The parser lays a `Trait` and an `Impl` out like an enum with no cases, so `plank check`, the editor and the formatter find their methods where an enum keeps its own. A method that is only a signature has `nil` where its body goes.
- `implement` in `codegen.pk` runs once every type is known and before any signature is read. Each method of the trait becomes `Type.name`, the impl's or else the trait's, with `Self` bound to the type the way `T` is bound in a generic. A contract on the trait's method is put in front of the impl's own.
- A generic type keeps what impls gave it in `extras`, and `fill` signs those each time the type is made with real types.
- `<T: Shape>` stays in the tree as the text of the type parameter. `meets` checks it once a call has worked out what `T` is, against `impls`, a set of `Type:Trait`.
- `plank.py` reads and formats traits, and refuses to compile them.

## Proofs

`compiler/prove.pk` runs a function once with names in place of its arguments. Nothing is compiled for it, though the file has to compile first.

- `Prover` keeps the value of each variable as a term Z3 can read, and `path`, a condition that says what is true at this point: the `requires`, the branches taken, and what earlier calls promised. Two ways through an `if` are walked one after the other, and `meet` joins them: a variable that differs becomes `(ite path a b)`. Every term gets a name, so the text grows with the function and not with the number of ways through it.
- `need` writes down something that has to be true here (a divisor that is not zero, a `requires`, an `ensures`), as a `Goal` with its path. After it, the rest may count on it.
- Each goal is one question: can the path be true and the goal false? No is a proof. Yes comes with arguments, and `breaking` asks again with small bounds to find ones that are easy to read.
- Ints are Z3's whole numbers put through `wrap`, which is exact for 64 bits. Its 64-bit vectors would say the same, but it cannot settle `a / b * b + a % b == a` with them in any useful time.
- Calling a function with a contract asks for its `requires`, then makes up a fresh value and assumes its `ensures`. So a function that calls itself needs a contract, and a proof can lean on one that is not there; `prove_file` follows who leans on whom, and takes `ok` back from anything that rests on less.
- `loop` stands one round for all of them. The invariants have to hold on the way in. Then every variable the body assigns gets a fresh value, the invariants are assumed of those, and the body runs once; each way to the next round has to keep them and shrink the `decreases`. After the loop, all that is left is the invariants and that the condition is false, joined with each `break`. What breaks such a goal may be a state the loop never gets to, so it is `open`, not `FAIL`. While the program runs, `kept` and `shrinks` in `codegen.pk` check the same clauses.
- A call that can lead back to the function being proved, by `calls_from`, has to shrink its `decreases`. A loop or a call with none marks the verdict `endless`, which `can_go_on` passes to everything that leans on it.
- Whatever it does not know throws its reason, which becomes a `skip`. `test.py` holds the verdicts for `tests/native/prove.pk`.

## What a function may touch

`hold_to_uses` in `codegen.pk` runs last, when every function is written out, and only if some function has a `uses`. The IR of a function names everything it calls or takes the address of, so there is nothing to work out about types, methods or generics: `reaches` is read straight from the text, constants that hold closures included. From each function with a `uses`, `hold` walks that graph breadth first. `touches` says which C functions of the runtime reach outside, and every `extern fn` is `c`. A new built-in that touches something has to go in `touches`.

In the tree a `uses` is a clause like `requires`, with a list of names where the condition goes; `promises` gives the clauses without it.

## Own structs

The check needs no pass of its own. Every own value carries `Val.from`, the stack slot of its owner, and `Frame.owners` says who is gone. `jump` and `branch` note that for the block they go to and `label` starts from what was noted, so `if`, loops, `and`, `break` and `try` all follow from the blocks the compiler writes anyway. A jump back to a block that is already written is a loop, and `meet` complains if something is missing that was there the first time.

- `take` moves a value out and leaves null in the slot. `borrow` notes what the call being written has in hand. Whatever a call gives back starts as a `temp`; a `let` renames it, and otherwise it goes at the end of the statement.
- A slot holds the value or null, so dropping is one call, `pk_drop`, and a value that is gone on one path only needs no flag.
- `pk_own` tells the runtime of every slot when its function starts and `pk_disown` forgets them when it returns. `pk_panic` empties the slots of all the functions it is about to jump over. The slots of the function with the `try` are left to its `catch`, which knows which of them belong to the `try`.
- `no_holding` keeps own types out of every other type, so there is no way to a second owner. That is what makes the rest enough.

## Constants

A `let` at the top of a file is a `Let` in the tree, an item like a function. `Gen.constant` works its value out again wherever the name stands, in a scope with nothing else in it, and LLVM folds that to one number. `steady` keeps it to literals, operators and other constants, so there is no code to run before `main` and nothing for tasks to share. `program` works each one out once into a frame it throws away, which is how a mistake in one nobody uses is still told. The prover does the same in `Prover.constant`.

## Proved indexes

`plank build --proved` runs `prove_indexes` between loading a program and compiling it. It walks each function with the same `Prover` that `plank prove` uses, with `reach` set. Then what the prover does not understand becomes a value nothing is known about, a `Term` with no name, where `plank prove` would give up. A list is known by its length alone. Each `xs[i]` leaves a `Goal` that points at its node, and when every goal of a node is proved the node's `sure` is set and `index_ptr` writes no check. A proved `invariant` works the same way.

What makes it safe is what it forgets. Lists are shared, so `forget` drops every length whenever any list may have grown or shrunk, and `Reach` decides what may do that: anything it does not know to be harmless. A clause it leans on is either proved or still checked while the program runs. `drop` runs where nothing shows it, so a program with a `drop` that changes a list is left alone. To test it, keep the checks it takes out, make them abort, and run random programs with shared lists, pops, throws and helpers.

A list nothing else can stand for keeps its length when others change. `owned` finds those: made by a `[]`, `chars` or `split` right where they get their name, and every use of the name is one that gives it no other (`keeps_in`). A closure is walked where it is written, knowing nothing of a variable that ever changes, and a variable that a closure changes is never known (`wild`). `test.py` has a program for each of these that is wrong without it.

`plank prove` uses the same walk, with `strict` set, for a function with lists or text in it: what is only checked as the program runs has to be proved too, and what an index needs is only reported.

The compiler makes promises about itself: the whole lexer, what writes numbers in a wasm file, and what finds a file and a line. `itself` in `test.py` proves them. `plank.py` skips `invariant` and `decreases` when it builds the compiler, and only then, because the one it builds then builds itself and keeps to them.

An `ensures`, and a `match` used as a value, are a closure called where it is written. `in_place` compiles that without the closure: each `return` stores its value and jumps to the end of it.

## Sized ints and --bare

A `u8` is an i64 like an `int`, always holding a number that fits; `cut` brings it back to size after each step. So lists, dicts, printing and closures needed next to nothing. `Val.plain` marks a number as it stands in the source, and `adapt` gives it the size the place wants. Only `to_c` and `from_c`, on the way to C and back, and `peek` and `poke` use the real width. What comes from C is widened here, since not every ABI promises clean upper bits.

`Gen(bare: true)` is the same generator with the runtime taken away: `call_c` throws, so anything that needs the runtime is an error on its own line, and `call_out` is what an `extern fn` goes through. `export` wraps each function for C. Every function gets `noimplicitfloat` and `noredzone`, which is what a kernel needs. An `ensures` needs a closure to check, so it is left to `plank prove`.

In the prover the bits are arithmetic: a mask that is known is a sum of `mod` and `div` pieces, which is exact, below 0 too. Two unknown numbers get only a few facts. What `peek` or C gives back is a new unknown.

## Plank in a page

`compiler/wasm.pk` turns the IR into a WebAssembly module, with no LLVM: the first piece of a backend of Plank's own. It reads only what `codegen.pk` writes, about 30 instructions, so a new one there needs a line here.

- The module joins `site/live/runtime.wasm`, the C runtime with `tools/live.c`, and shares its memory, function table and stack pointer. A pointer is an i32 in a local and 8 bytes in memory, so `codegen.pk`'s offsets hold. In the runtime, a pointer the IR also reads is `_Alignas(8)`.
- An `alloca` that is only loaded and stored is a local. The rest are in a frame on the runtime's stack.
- `order_blocks` finds the dominators and `tree` writes nested blocks from them (Ramsey, "Beyond Relooper"). A function with a `try` is a loop around a switch: `longjmp` is a wasm exception, and `setjmp` writes the function's frame and the block to go on from into the `jmp_buf`, so a catch knows whether a throw is its own.
- The collector cannot see wasm's locals, so in a page nothing is freed.

`tools/gen-live.py` makes `runtime.wasm` with Zig's C compiler, when the runtime has changed, and `compiler.wasm` by having Plank compile itself. `site/live/worker.js` runs the two off the page's thread, for the landing and for every program in the book. `test.py` runs the examples, the tests and the error messages this way too, in Node, and they have to come out the same.

## Functions in English

Nothing after the loader knows about them. `fill_in` in `compiler/loader.pk` looks at each file as it is read: a function whose body is only strings (`english_of`) gets the body of the function by that name in `main.written.pk`, if the comment over it there is the same English and the first line is the same. The lines keep the numbers of the written file, so a mistake in it is reported there. One with no Plank becomes a function that throws, plus an error, so the rest of the program is still checked.

`compiler/write.pk` is `plank write`. It loads the program with room for what is missing (`prog.wanted`), and for each one sends the rules of the language, the `plank doc` table, the program's signatures and the English. The answer goes through the parser, the compiler and then `verdict_on`: `prove_named` when the function is one `beyond` lets the prover walk, else `check_file`. Whatever they say goes back with the next question.

`prove_named` is stricter than `plank prove`. A proof that only holds if the function finishes is refused, since a loop that never ends would keep any promise. And one that calls a function with no Plank yet waits, since that function is only a throw until then; it is settled when the last one is written. A `decreases` over the body of an answer is the one clause a model may add, and `fill_in` joins it to the clauses of the function in English. `test.py` does all of that with a pretend model, a shell command that prints answers from files.

A ``` block is only another way to write a string: `fenced` in the lexer gives a `str` token that holds the block without its indent, marks included, and `plank fmt` prints a string like that (`is_fence`) as a block again. So `english_of` needs to know nothing about it. `wording` compares what a function says word by word, but exactly when there is code in it, since an indent means something in Python. For a body that is one block of C, `same_as_c` in `compiler/check.pk` wraps the C as `plank_c`, links it to the same kind of program `plank check` makes, and has each random call compare the two. `source` in `compiler/build.pk` blanks everything in a `.md` file but its Plank, so the line numbers in errors are right.

## Packages

`package_path` in `compiler/loader.pk` turns `github.com/user/repo@tag/file.pk` into a file under `~/.plank/pkg`, and `fetch_package` gets it with curl. With a `plank.lock` in the folder or above, the tag is swapped for the commit first, so the file comes from a folder named after the commit and two programs can pin the same tag differently. `plank lock` is the same loading with permission to ask `git ls-remote` for what is missing.

## The language server

`compiler/lsp.pk` is `plank lsp`. It has no model of the language of its own: for every change it compiles what is in the editor, up to but not including clang, which takes a few milliseconds for most programs.

- Mistakes are `prog.errors`, and the quoted name in a message says which word to mark.
- A variable's type comes from `seen`, which `declare` in `codegen.pk` fills in.
- What stands left of a dot: the program is compiled again with a method there that nothing has, and the compiler's own complaint, `[int] has no method plank__here()`, names the type. A half-typed line becomes a whole one that way too.
- Functions, types, fields and methods come from the tree, their comments from the lines above them.
- The three `pk_` functions it needs, a message in, a message out and `%20` as a space, are in the runtime.

`tests/lsp.py` asks it what an editor asks. `editors/vscode/test` does the same from inside a real VS Code.

## The pipeline

Source goes through four steps, each a plain function or class:

1. **Lex.** One regex, a loop, a list of tokens. Strings get a small hand scanner instead, because `\(...)` can hold strings of its own. `unescape` decodes escapes, keeps UTF-8 intact, and hands interpolations back as source for the parser. Newlines are tokens so statements can end without semicolons; inside parentheses they are dropped.
2. **Parse.** `load` parses the main file and every file it imports, once each. An import path starting with `github.com/` maps to `~/.plank/pkg/github.com/user/repo@ref/...` and is fetched with curl from raw.githubusercontent.com the first time, including files the package imports relatively. An import with `as x` goes through `qualify`, which renames every top-level name in that file to `x.name` and rewrites the module's own references to match, so the rest of the compiler sees one flat program with no clashes; `x.f(...)` in the importer is a method call on a name the codegen knows is a module. Lines in the k-th file are numbered from k million, so a single line number carries the file too, and `locate` turns it back into a path and a line for every error, compile time or run time. Recursive descent for statements, Pratt for expressions. Precedence lives in one dict.
3. **Codegen.** `program` names every struct first, so fields can mention structs declared later, then declares every function and method (`Point.length` becomes `pk_Point.length` with `self` as its first argument), then fills in the bodies. A struct value is a pointer to a heap LLVM struct. An enum value is a pointer to a tag and enough 8-byte slots for its biggest case; `match` on an enum is one LLVM `switch` on the tag, and the compiler counts the cases it saw to refuse a match that misses one. `arrange` lines up positional and labeled arguments and fills defaults, for calls and struct building alike. A generic function is kept as its AST; `call_generic` evaluates the non-closure arguments, `unify` matches their types against the parameter types to bind each type parameter, `specialize` deep-copies the AST with the names substituted, and the copy is compiled once per distinct binding under a name like `first<int>`. A tuple type like `(int, str)` is a struct named exactly that with fields `_0` and `_1`, made by `tuple_struct` the first time it is named, so `t.0` is a field read and the formatter prints the field back as `.0`. Generic structs work the same way through `instantiate_struct`: `Stack<int>` becomes a real struct, with its methods compiled as `Stack<int>.push`, the first time the name is used in a type or a call; `Stack(items: [1])` binds `T` from the fields with the same `unify`. An optional `T?` is a pointer to a boxed `T`, null for `nil`; `coerce` does the boxing wherever a value lands in an optional slot (let, assignment, return, arguments, append). A closure is a pointer to two words, code and environment; the environment is an array of pointers to the variables it uses. `captures` scans each function for names any lambda mentions, and `declare` puts exactly those variables on the heap so a closure can outlive the call. A top-level function used as a value gets a constant closure around a small wrapper. A closure with no `->` is compiled once as a probe, where the first `return` sets the type, then thrown away and compiled for real. `match` as a value is parsed into a closure around a `match` statement whose arms `return`, so one code path handles both, at the price of a closure call. `try` calls `setjmp` through the runtime's stack of handlers; `pk_panic`, which every runtime error goes through, `longjmp`s to the newest one instead of exiting. A function that contains a `try` keeps all its variables in memory rather than registers, so values set before a throw are still there after it, and `return`, `break` and `continue` pop the handlers they jump out of. `==` on a list, dict, tuple, struct, enum or optional calls a private `eq.<type>` function generated once per type and registered before its body, so a struct that holds itself through an optional compares fine. There is no separate type checker. Every expression returns a pair of LLVM value and Plank type, and the operator and call rules check the types as they go. Variables are `alloca` slots; LLVM's mem2reg turns them into registers at O2.
4. **Optimize and link.** llvmlite's new pass manager at O2, then the target machine emits a Mach-O or ELF object, and the system `cc` links it with `RUNTIME`, libc and libm. `RUNTIME` opens with the collector: every allocation carries a header naming its slot in a table; a collection sorts the table by address, scans the stack, the registers (spilled with `__builtin_unwind_init`; `setjmp` alone hides rbp on Linux, where glibc scrambles it) and the open `try` frames for words that point into a block, follows those through every non-string block, and frees what was never reached. Strings are marked atomic and never scanned. Runtime helpers that hold a caller's pointer only in a C local bump `pk_hold` so no collection can run under them; the stress mode in `test.py` is what found that this was needed. A collection runs once as many bytes have been allocated as survived the last one, so a steady program keeps a steady footprint. The generated C `main` hands `argc` and `argv` to the runtime for `args()`. `--static` adds `-static` to the link on Linux, so the binary carries libc with it; macOS cannot do that and says so. Nothing is freed yet: programs run and exit, and the OS takes the memory back.

User functions are named `pk.name` in the IR, methods `pk.Type.name`. The dot cannot appear in a C name, so nothing you call a function can collide with libc or the runtime's `pk_` helpers. A generated C `main` calls `pk.main` and returns 0.

## The AI library

`lib/ai.pk` is ordinary Plank on top of `http`, `json_quote` and `json_parse`. A `Model` has one method that matters, `step(history, tools)`: the conversation so far goes in as `[Json]` messages in Anthropic's shape, the model's next content blocks come out. `ask` is one step; `Agent.run` loops steps, runs the `tool_use` blocks through each `Tool`'s closure inside `attempt`, and appends a `tool_result` message until a reply has no tool calls. Memory is that history written to a file as a JSON array; `trim` bounds it by dropping the oldest messages and cutting only at a turn start (a user message that is plain text), falling back to the nearest earlier one. The mock model is a function of the last message, which is what keeps the examples byte-stable in CI. Requests go through `pk_http` (curl on argv), so a prompt is limited by ARG_MAX; sending the body from a file is the upgrade when that bites. `tool fn` is a parse-time rewrite in `expand_tools` (run per file, before `qualify`): the parser marks the `Fn`, the lexer hands it the comment block above as `doc`, and the loader appends a generated `name_tool()` that calls `ai.tool` with a params dict taken from the signature and a closure that unpacks the `Json` arguments by type. The formatter prints the marked `Fn` back as `tool fn`, so the generated function never shows up in `plank fmt`. `tool` is a contextual keyword (only before `fn` at the top level), so `ai.tool(...)` and variables called tool keep working. Local models speak OpenAI's tool format: `step_openai` runs `to_openai` on the history (tool_use blocks become `tool_calls`, tool_result blocks become `tool` messages) and `from_openai` on the reply, so the agent loop never knows which provider it is talking to. `ask_json` is `ask` plus `unfence` and `json_parse` with one corrective retry; it needs no provider support for a JSON mode, so it works on every model. `ai.turing()` is just `ai.local` pointed at Turing's server on port 8127. `to_openai` and `from_openai` are pure functions, which is how `tests/local.pk` covers them without a server.

## Evidence

`plank prove --cert` writes, for each function it proved, the definitions and every question Z3 answered `unsat`, so the answers can be checked again without Plank. Whether the questions were the right ones is another matter, and `tools/soundness.py` is the check on that: it runs random functions, gives each a contract that held on those runs or misses by one, and then runs everything called `ok` on edge values, everything called `FAIL` on the arguments named, and builds with `--proved` against builds without.
