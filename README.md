<img src="site/icon.svg" width="80" alt="Plank logo" style="border-radius:18px">

[![version](https://img.shields.io/github/v/release/nulljosh/plank?label=version&color=blue)](https://github.com/nulljosh/plank/releases) [![tests](https://img.shields.io/github/actions/workflow/status/nulljosh/plank/test.yml?label=tests)](https://github.com/nulljosh/plank/actions) ![license](https://img.shields.io/badge/license-MIT-green) ![one file](https://img.shields.io/badge/compiler-one%20file-black)

# Plank

A small compiled language, written in itself. Write structs, enums, closures, lists and dicts; get a native binary. LLVM does the optimizing. The first compiler, one Python file, is still here, and you can read it in an evening.

```
enum Shape {
  circle(r: float)
  rect(w: float, h: float)

  fn area() -> float {
    match self {
      .circle(r) { return 3.14159 * r * r }
      .rect(w, h) { return w * h }
    }
  }
}

fn main() {
  let shapes = [Shape.circle(1.0), Shape.rect(w: 2.0, h: 3.0)]
  let big = shapes.filter(fn(s) => s.area() > 4.0)
  print("\(len(big)) of \(len(shapes)) are big:", big)   # 1 of 2 are big: [rect(w: 2, h: 3)]
}
```

Try it without installing anything: the [landing page](https://plank.jaybulb.com/#programs) and every program in [the book](https://plank.jaybulb.com/book/) run in the page, compiler and all.

## Install

```
brew install nulljosh/tap/plank-lang
```

It needs clang 15 or newer and nothing else. macOS has it once the command line tools are in. Without Homebrew, take `plank-VERSION.tar.gz` from the [latest release](https://github.com/nulljosh/plank/releases/latest), then `make` and `make install`. From a clone, `./plank` runs the Python compiler, which fetches llvmlite through `uv` the first time.

## Use

```
plank run file.pk [args]     compile and run
plank build file.pk          native binary (--static for a portable Linux one)
plank build --bare file.pk   an object file with no runtime, for a kernel or a C program
plank build --proved file.pk leave out the index checks that are proved never to fail
plank emit file.pk           print the LLVM IR
plank check file.pk          try contracts on random arguments
plank prove file.pk          show a contract holds for every argument there is
plank prove --cert dir a.pk  keep the questions it asked Z3, to ask again without Plank
plank repl                   try it a line at a time
plank lsp                    what your editor talks to
plank write file.pk          give functions written in English their Plank
plank lock [--update] a.pk   pin the packages it imports to exact commits, in plank.lock
plank test [dir]             run every .pk in a folder; each passes by printing ok
plank fmt [--check]          lay out .pk files the house way
plank doc [name]             the built-ins
```

## Write it in English

```
fn slug(title: str) -> str
  ensures { not (" " in result) }
{
  "Lowercase the title, turn every run of spaces into one dash, and drop other punctuation."
}
```

`plank write main.pk` asks a model for the Plank, sends it back until it compiles and keeps its contract (proved for every input when it is about ints), and saves it in `main.written.pk`. You read that file and check it in. Builds only use the saved copy, so they need no model and always make the same program. It needs `ANTHROPIC_API_KEY`, or `PLANK_WRITER` set to a command that answers, such as `claude -p`.

The body can be in another language too. This becomes Plank, and is kept only if it gives the same answers as the C on 200 random calls:

````
fn gcd(a: int, b: int) -> int
  requires { a >= 0 and b >= 0 }
{
  ```c
  while (b) {
      long t = a % b;
      a = b;
      b = t;
  }
  return a;
  ```
}
````

A Markdown file with ```` ```plank ```` blocks runs as it is: `plank run notes.md`.

## Contracts

Say what a function needs and what it promises. Plank checks both every time it runs, and `plank check` goes looking for arguments that break them.

```
fn mean(xs: [int]) -> int
  ensures { result <= xs.max()! }
{
  return xs.sum() / len(xs)
}
```

`plank check mean.pk` fails it with `mean([])`: division by zero. The idea comes from Anthropic's [Rattle](https://github.com/anthropics/rattle), which proves its contracts. A pass means nothing broke in 200 tries.

`plank prove` goes the rest of the way for functions on ints and bools, and follows how long lists are. It asks [Z3](https://github.com/Z3Prover/z3) for an argument that breaks the contract, out of all of them, and either there is none or you see it:

```
$ plank prove middle.pk
FAIL middle
     middle(1, 9223372036854775807)
     middle.pk:5: middle() ensures this
```

That is `(a + b) / 2`, which goes wrong when the sum no longer fits. `plank check` never finds it.

What an `ok` takes on trust is written down in [docs/TRUST.md](docs/TRUST.md), and how often a model can write code that gets one is in [docs/EVAL.md](docs/EVAL.md). There is a [skill](skills/plank-proofs/SKILL.md) that teaches it to.

A loop says what stays true in it, and why it ends:

```
while i < n
  invariant { total * 2 == i * (i + 1) }
  decreases { n - i }
{
```

## Limits

```
fn total(prices: [float]) -> float
  uses { }
```

`uses` says what a function may touch: `files`, `network`, `shell`, `input` or `c`, or nothing at all. The compiler follows every call it makes, and will not build a program where one goes further. Put it on a function written in English and the model that writes it cannot reach past it.

## Traits

```
trait Shape {
  fn area() -> float
}
fn total<T: Shape>(xs: [T]) -> float
```

A trait names what a type can do, an `impl` says how, and `<T: Shape>` takes any type that has one. A trait's method can have a body that every impl gets, and a contract that every impl must keep. Structs, enums, `int` and `str` can all have impls. Each use is compiled for its real type, so a trait costs nothing at run time. The idea comes from Rust.

## Tasks

```
let sizes = parallel(photos, shrink)      # map, on every core
let t = spawn(fn() => search(books))      # meanwhile; t.wait() is the answer
```

Tasks work on copies and share nothing, so there are no locks and no data races. `Channel<T>` carries values between them. If every task ends up waiting, Plank stops with the line that waits instead of hanging.

## Learn

- **[The Plank Book](book/)**: from hello world to how the compiler works. Every program in it is compiled and checked by the test suite.
- [`docs/SPEC.md`](docs/SPEC.md): the reference, every rule on one page.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): the compiler, file by file.
- [`docs/COMPARE.md`](docs/COMPARE.md): how it stacks up against Python, Ruby and Swift.
- [`docs/ROADMAP.md`](docs/ROADMAP.md): what comes next, to 100 and to 1000.

## In your editor

`plank lsp` marks every mistake as you type, says what a name is, completes it, jumps to where it comes from and formats on save. For VS Code, take `plank-vscode-VERSION.vsix` from the [latest release](https://github.com/nulljosh/plank/releases/latest) and run `code --install-extension` on it. Neovim, Helix and others need a few lines: [`docs/EDITORS.md`](docs/EDITORS.md).

## Develop

The `plank` you install is written in Plank: `compiler/` holds it, about 6,000 lines. It builds itself, and the copy writes exactly the same code. `plank.py` is where it started, one Python file that does the same job. It builds the first copy, and it is the one to read. `test.py` holds the two to the same output, errors and exit codes, with one difference: `plank.py` stops at the first mistake and the installed one lists them all.

```
python3 test.py          # every example, app, test and book program, then all of it again under GC stress
python3 test.py PLANK    # the same, for another plank, like the one tools/pack.sh makes
```

MIT licensed. Free, and it stays free.
