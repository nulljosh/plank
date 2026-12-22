# Preface

This book teaches Plank from the first line to the inside of the compiler. You need to have written a little code in something, Python or JavaScript or Swift, and to be curious about what happens after you press run.

Plank is a small language that compiles to real machine code, and its compiler is written in Plank. The first chapters teach you to write it. The last one opens the compiler, so that by the end there is nothing about the language you have to take on trust.

Read the chapters in order the first time. Each one builds on the last and ends with a few things to try. On the web, every whole program has a Run button: change it and press it. The compiler is in the page with you, so nothing is sent anywhere and nothing has to be installed. A few programs need more than a page has, such as a shell, and say so.

A block like this one is a program:

```plank
fn main() {
  print("hello, reader")
}
```

and the block under it is what it prints:

```output
hello, reader
```

Plank's own tests compile every program in this book, run it, and check that it prints exactly that.

## Getting Plank

<!-- index: installing Plank -->

On a Mac or Linux with Homebrew:

```
brew install nulljosh/tap/plank-lang
```

Plank uses `clang` to finish your programs. On a Mac it comes with the Xcode command line tools; on Linux, install version 15 or newer. Check that it worked:

```
plank --version
```
