# 13. Inside the compiler

You can now write Plank, and you have built something with it. This last chapter is about how Plank works, following the road from Figure 1-1 one step at a time, because the point of the language is that you can understand all of it. Open `plank.py` next to this chapter. It reads top to bottom in the same order as the steps below.

## Four steps

<!-- index: compiler; lexer; parser -->

1. **Lex.** One regular expression and a small loop cut your text into tokens: names, numbers, strings, symbols. `let x = 1 + 2` becomes `let`, `x`, `=`, `1`, `+`, `2`. String interpolation is handled here too, by lexing what is inside `\( )` as code.
2. **Parse.** A recursive-descent parser turns tokens into a tree. Each piece of syntax has a small method on `Parser`: `stmt`, `if_`, `match`, `struct`, `fn` and so on. Expressions use a Pratt parser, which gets operator precedence right with one small table instead of a function per level.
3. **Generate.** One walk over the tree emits LLVM IR, a portable assembly language, and checks types as it goes. This is the biggest part of the file. When it sees `a + b`, it looks at the types of both sides, refuses if they differ, and emits an integer add, a float add or a call to the string joiner.
4. **Link.** LLVM optimizes the IR and turns it into machine code for your processor. Your system's C compiler links that with a small runtime and the C library into a binary.

## See it for yourself

`plank tokens` prints what the lexer made of a file, one token per line with its line number:

```
plank tokens examples/fib.pk
```

and `plank ast` the tree the parser built from them:

```
plank ast examples/fib.pk
```

`plank emit` prints the IR for any program:

```
plank emit examples/fib.pk
```

You will see `fib` as a function that compares, branches and calls itself, much like the source. Run it on a program with a list or a closure to see how those are built out of plain memory and function pointers.

## Where values live

<!-- index: memory -->

Ints, floats and bools live in registers and on the stack, like in C. Strings, lists, dicts, structs, enums and closures live on the heap and are passed around as pointers, which is why they are shared, as Figure 5-1 showed.

Nothing is ever freed by hand. A garbage collector runs now and then: it finds every object the program can still reach, starting from the stack and globals, marks them, and frees the rest. Figure 13-1 shows one collection.

![Mark and sweep. Anything a root can reach, directly or through other blocks, survives.](art/collector.svg)

It never moves anything, which keeps it short. The test suite runs everything a second time with the collector firing every 4KB, to shake out any place that forgets to tell it about a pointer.

## Why LLVM

<!-- index: LLVM -->

Writing a code generator for every processor is the part of a compiler that takes years. LLVM already did it, and does register allocation and optimization better than a small project could. Plank's job ends at producing correct IR, which is a job one file can do. That is the whole trick: pick the one piece you can borrow without hiding how anything works.

<!-- index: WebAssembly; Run button -->

There is one place LLVM does not go: a web page. The Run buttons in this book use a second, much smaller generator, `compiler/wasm.pk`, that turns the same IR into WebAssembly. It leaves the optimizing to the browser. You can use it too, by ending the name in `.wasm`:

```
plank build hello.pk -o hello.wasm
```

The compiler in the page was made the same way, by Plank compiling itself.

<!-- index: --bare; kernels and drivers; unsafe -->

And there is one place even the runtime does not go: under the operating system. A driver has no collector and nobody to ask for memory, so `plank build --bare` leaves both out, and the compiler turns down anything that would need them. What is left is numbers, bits and raw memory, which is what hardware is made of:

```
unsafe {
  while bit_and(peek_u32(base + 0x18), 0x20) != 0 { }  # wait until the port has room
  poke_u32(base, u32(byte))                            # and hand it the byte
}
```

`unsafe` means that nobody checks the address for you. Everything around it is checked as usual, and `plank prove` reads all of it.

## How fast is it?

<!-- index: speed; Fibonacci numbers > timed in five languages -->

Five small programs, written the same way in five languages, are in the `bench/` folder, and plank.jaybulb.com/bench has the times of all of them. Two are in Figure 13-2. One is the `fib` from Chapter 4, which is nothing but function calls. The other puts two million numbers into a dict and counts them. The times are from a 2017 iMac with an Intel Core i5. Each is the best of five runs of the whole program, from start to exit.

![Seconds to run each program; shorter is better. The compiled languages are timed as finished programs, without the time to compile them.](art/bench.svg)

On `fib`, Plank and C land in the same place, and the gap between them is smaller than the gap between two runs of either. That is LLVM at work: the machine code is close to the same. Swift does a little more checking, because it stops the program when a sum gets too big for an `int`, and Plank does not. Python and Ruby read the program as they run it and take more than thirty times as long.

The dict test is kinder to them, since their dicts are written in C and most of the work happens there. C sits it out because it has no dict of its own.

Small programs do not describe a language. They do tell you that a loop over a few million things is not worth worrying about. Run `python3 bench/run.py` to get the numbers for your machine, and distrust any chart, this one included, that you cannot rerun.

## Where to go next

- Appendix A is the reference: every rule of the language on one page. It is `docs/SPEC.md`, printed here.
- Appendix B maps `plank.py`, section by section. It is `docs/ARCHITECTURE.md`, printed here.
- `apps/calc.pk` is a calculator with its own tokenizer and parser, written in Plank. It is the same four steps in miniature.
- `compiler/` is Plank's compiler written in Plank, and it is the `plank` you installed. `lexer.pk`, `parser.pk` and `codegen.pk` are the steps in this chapter, and `plank.pk` is the command line. It compiles itself, and the copy it makes writes the same code it does. What ships is that code, as LLVM IR, so your machine needs only clang to build it.

Change something. Add a built-in, make an error message friendlier, add a case to `match`. Run `python3 test.py`. That is how every feature in this book got there.

## Summary

Plank's compiler is four steps in one file: lex, parse, generate and link. `plank tokens`, `plank ast` and `plank emit` let you watch each one. Simple values live in registers and on the stack, everything else on the heap, and a mark-and-sweep collector frees what nothing reaches. LLVM does the part that takes years and is why the result runs at the speed of C, so the rest fits in a file you can read.

> **Try it yourself**
>
> 1. Run `plank tokens`, `plank ast` and `plank emit` on the same small program and match each line of output to Figure 1-1.
> 2. Find `def lex` in `plank.py` and read it start to finish. How long did it take?
> 3. Make one error message in `plank.py` friendlier and run `python3 test.py`.
