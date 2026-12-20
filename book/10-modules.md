# 10. Programs in more than one file

One file is enough for a long time. Split a program when you want to use part of it somewhere else, when you want to test part of it on its own, or when you keep scrolling past the same hundred lines to reach the ones you are working on.

## import

<!-- index: import; modules => import -->

`import` pulls in everything another file defines. Paths are relative to the file doing the importing:

```
import "lib/money.pk"
```

For bigger programs, give the file a name so its functions do not collide with yours:

```
import "lib/shapes.pk" as shapes

fn main() {
  print(shapes.area_of(shapes.Kind.square(3.0)))
}
```

Inside `shapes.pk` nothing changes; it uses its own names plainly. A file is read once, however many times it is imported.

Two files can both define `parse` as long as at least one of them is imported `as` something. Without a name, the two would collide and Plank says so.

There is no `public` or `private`. Everything in a file can be used by whoever imports it, so put a comment above the parts meant for others and keep helpers at the bottom.

## Packages

<!-- index: packages -->

An import that starts with `github.com/` is a package. Plank fetches the file the first time, keeps it under `~/.plank/pkg`, and reads it from there after that:

```
import "github.com/nulljosh/plank@v3.1.0/examples/lib/money.pk" as money
```

`@v3.1.0` pins a tag.

A tag can be moved, though, and `@main` moves every day. When a program matters, run `plank lock main.pk`. It writes `plank.lock` beside it, with the exact commit each package is at now. Check that file in, and everyone who builds your program gets the same code you did, until you run `plank lock --update main.pk`.

> **Note** There is no registry. A package is a file in a git repository, and the tag says which version of it you mean.

## Tests

<!-- index: tests -->

A test in Plank is a program that prints `ok`. Put checks in it with `assert`:

```plank
fn add(a: int, b: int) -> int {
  return a + b
}

fn main() {
  assert(add(2, 2) == 4, "two and two")
  assert(add(-1, 1) == 0)
  print("ok")
}
```

```output
ok
```

`plank test` runs every `.pk` in `tests/` and reports any that did not print `ok`. Plank's own test suite works this way.

## A worked example: a module with its tests

<!-- index: tests > for a module; temperatures -->

Suppose a recipe script and a weather script both need to convert temperatures. Put the conversions in a file of their own. A listing with a name above it is a file you can save under that name:

```plank temps.pk
# Convert between Celsius and Fahrenheit, and read either from text like "20C" or "68 F".
fn to_f(c: float) -> float {
  return c * 9.0 / 5.0 + 32.0
}

fn to_c(f: float) -> float {
  return (f - 32.0) * 5.0 / 9.0
}

# Always gives Celsius. Throws when the text is not a temperature.
fn read_c(text: str) -> float {
  let parts = text.trim().upper().captures("^(-?[0-9.]+) *([CF])$")
  if let p = parts {
    let n = float(p[1])
    return if p[2] == "C" { n } else { to_c(n) }
  }
  throw "\(text) is not a temperature"
}
```

Now the program that uses it. The name after `as` says where each function comes from:

```plank oven.pk
import "temps.pk" as temps

fn main() {
  for dial in ["350F", "180 c", "hot"] {
    try {
      let c = temps.read_c(dial)
      print(dial, "is", fixed(c, 0), "C or", fixed(temps.to_f(c), 0), "F")
    } catch err {
      print(err)
    }
  }
}
```

```output
350F is 177 C or 350 F
180 c is 180 C or 356 F
hot is not a temperature
```

The module deserves a test, because two scripts are about to trust it. Pick values you know for certain: water freezes at 0 C and 32 F, boils at 100 and 212, and the scales meet at -40. Then check that bad input is refused, which is the test people forget:

```plank tests/temps.pk
import "../temps.pk" as temps

fn main() {
  assert(temps.to_f(0.0) == 32.0, "freezing")
  assert(temps.to_f(100.0) == 212.0, "boiling")
  assert(temps.to_c(-40.0) == -40.0, "where the scales meet")
  assert(temps.read_c("68F") == 20.0, "reads Fahrenheit")
  assert(attempt(fn() => temps.read_c("warm")).error() != nil, "refuses words")
  print("ok")
}
```

```session
$ plank test
ok   tests/temps.pk
1 of 1 passed
$ plank run oven.pk | head -1
350F is 177 C or 350 F
```

`attempt` runs a closure and turns a throw into a `Result`, so a test can ask for the failure it expects. `tests/temps.pk` sits one folder down, so its import starts with `../`.

When you find a bug in `temps.pk`, write the assert that fails first, then fix the bug. The assert stays, and that bug cannot come back without telling you.

## Tidy code

<!-- index: formatting code -->

`plank fmt` lays out your files the house way: two-space indents, one statement per line, blocks opened on the same line. `plank fmt --check` only reports, which is what you want in CI. Every program in this book passes it.

## Shipping

<!-- index: building a program to share -->

`plank build app.pk` makes a native binary. On Linux, `plank build app.pk --static` makes one with no shared libraries at all, which you can copy to any Linux machine and run.

## Summary

`import` pulls in another file, and `as` keeps its names under one prefix. A package is a file in a git repository, pinned by tag. Tests are programs that print `ok`, `plank fmt` keeps code tidy, and `plank build` ships a binary. Next you will script a model.

> **Try it yourself**
>
> 1. Move a struct into its own file and import it.
> 2. Import the same file `as` a module and call one function through the module name.
> 3. Add Kelvin to `temps.pk`, with a test for absolute zero.
