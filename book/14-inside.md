# 14. Inside the compiler

This last chapter follows the road from Figure 1-1 one step at a time. The compiler is the `compiler/` folder of Plank's repository. It is written in Plank, so you can already read it.

## Four steps

<!-- index: compiler; lexer; parser -->

1. **Lex.** `lexer.pk` cuts your text into tokens: names, numbers, strings, symbols. `let x = 1 + 2` becomes `let`, `x`, `=`, `1`, `+`, `2`.
2. **Parse.** `parser.pk` turns the tokens into a tree. Each piece of syntax has a small method on `Parser`. One table says how tightly each operator binds, so `2 + 3 * 4` comes out right.
3. **Generate.** `codegen.pk` walks the tree once, checks types as it goes, and writes LLVM IR, a portable assembly language. When it sees `a + b`, it looks at the types of both sides, refuses if they differ, and writes an integer add, a float add or a call to the string joiner.
4. **Link.** `build.pk` hands the IR to `clang`, which optimizes it, turns it into machine code for your processor and joins it with Plank's small C runtime.

A compiler written in its own language needs a first copy from somewhere. `plank.py` is that: the same four steps in one Python file. It builds the first `plank`, and that `plank` builds itself from then on. The tests check that both read every program the same way.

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

You will see `fib` as a function that compares, branches and calls itself, much like the source. Run it on a program with a list or a closure to see how those are built.

## Where values live

<!-- index: memory -->

Ints, floats and bools live in registers and on the stack, like in C. Strings, lists, dicts, structs, enums and closures live on the heap and are passed around as pointers, which is why they are shared, as Figure 5-1 showed.

An `own struct` is freed when its owner is done. Everything else is left to a garbage collector that runs now and then: it finds every object the program can still reach, starting from the stack and globals, marks them, and frees the rest. Figure 14-1 shows one collection.

![Mark and sweep. Anything a root can reach, directly or through other blocks, survives.](art/collector.svg)

The test suite runs everything a second time with the collector firing every 4KB, to shake out any place where it frees something too soon.

## Why LLVM

<!-- index: LLVM -->

Writing a code generator for every processor is the part of a compiler that takes years, and LLVM, which is inside `clang`, already did it. Plank's job ends at producing correct IR.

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

Five small programs, written the same way in five languages, are in the `bench/` folder, and plank.jaybulb.com/bench has the times of all of them. Two are in Figure 14-2. One is the `fib` from Chapter 4, which is nothing but function calls. The other puts two million numbers into a dict and counts them. The times are from a 2017 iMac with an Intel Core i5. Each is the best of five runs of the whole program, from start to exit.

![Seconds to run each program; shorter is better. The compiled languages are timed as finished programs, without the time to compile them.](art/bench.svg)

On `fib`, Plank and C land in the same place, because LLVM makes nearly the same machine code of both. Swift does a little more checking, because it stops the program when a sum gets too big for an `int`, and Plank does not. Python and Ruby read the program as they run it and take more than thirty times as long.

The dict test is kinder to them, since their dicts are written in C and most of the work happens there. C sits it out because it has no dict of its own.

Small programs do not describe a language. Run `plank run bench/run.pk` to get the numbers for your machine.

## Where to go next

What you have learned stays true. The language is finished since Plank 100, and every new version has to run the programs of every old one, back to 5.0, before it goes out.

- Appendix A is the reference: every rule of the language on one page.
- [docs/ARCHITECTURE.md](https://github.com/nulljosh/plank/blob/main/docs/ARCHITECTURE.md) is the map of the compiler, for when you want to change it.
- `apps/calc.pk` is a calculator with its own tokenizer and parser. It is the first two steps in miniature.

> **Try it yourself**
>
> 1. Run `plank tokens`, `plank ast` and `plank emit` on the same small program and match each line of output to Figure 1-1.
> 2. Find `fn lex` in `compiler/lexer.pk` and read it start to finish.
> 3. Make one error message in `compiler/codegen.pk` friendlier, build it with `plank build compiler/plank.pk -o mine`, and see `./mine` say it.
