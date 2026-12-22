# 7. When things are missing or wrong

## Optionals

<!-- index: optionals; nil -->

Some answers might not exist: the position of a word that is not in a list, the value of a key that is not in a dict. Plank writes that as an optional. `int?` means an int or `nil`.

```plank
fn find(xs: [str], want: str) -> int? {
  for i, x in xs {
    if x == want {
      return i
    }
  }
  return nil
}

fn main() {
  let langs = ["swift", "ruby", "plank"]
  if let i = find(langs, "plank") {
    print("found at", i)
  }
  print(find(langs, "cobol") ?? -1)
}
```

```output
found at 2
-1
```

You cannot do arithmetic on an `int?` directly; you have to say what happens when it is `nil`. There are three ways:

- `if let i = maybe { ... }` runs the block only when there is a value, with `i` as a plain `int` inside
- `maybe ?? fallback` gives the value, or the fallback
- `maybe!` gives the value, or stops the program with the line number if there is none

Nothing that is not marked with `?` can ever be `nil`. When you see a plain `int`, it is always there. Figure 7-1 shows what an optional is in memory, and the three ways to open one.

![An int? is a pointer to a box holding the int, or no box at all.](art/optional.svg)

## Errors that stop the program

<!-- index: errors > that stop the program -->

Some mistakes only show up when the program runs: reading past the end of a list, a missing dict key, `int("forty")`. Plank stops and tells you exactly where:

```
prog.pk:3: int() got text that is not a whole number
```

## try and catch

<!-- index: try; catch; throw; exceptions => try -->

Any of those can be caught. `throw` raises your own:

```plank
fn parse_age(text: str) -> int {
  let n = int(text)
  if n < 0 {
    throw "\(n) is not an age"
  }
  return n
}

fn main() {
  for t in ["36", "-4", "forty"] {
    try {
      print(parse_age(t))
    } catch err {
      print("no good:", err)
    }
  }
}
```

```output
36
no good: -4 is not an age
no good: int() got text that is not a whole number
```

## Contracts

<!-- index: contracts; requires; ensures; old; plank check; plank prove; proofs -->

A function can say what it needs and what it promises. `requires` is checked on the way in, `ensures` on the way out, where `result` is the value being returned:

```plank
fn share(total: int, people: int) -> int
  requires { people > 0 }
  ensures { result * people <= total }
{
  return total / people
}

fn main() {
  print(share(10, 3))
  try {
    print(share(10, 0))
  } catch err {
    print("no good:", err)
  }
}
```

```output
3
no good: share() requires this, got total = 10, people = 0
```

The message shows who is at fault. A broken `requires` is the caller's mistake, and a broken `ensures` is the function's own.

This one has a bug. Run `plank check` on the file and Plank makes up arguments until something gives:

```
$ plank check share.pk
FAIL share
     share(-2, 4)
     share() ensures this, gave 0 for total = -2, people = 4
```

Nobody thought about a negative total. Dividing rounds toward zero, so the promise was wrong. Add `requires { total >= 0 }` and the check passes.

When a function changes something, `old(x)` in an `ensures` is what `x` was before: `ensures { len(xs) == old(len(xs)) + 1 }`.

A pass means Plank tried 200 sets of arguments and none broke the contract. That is good evidence, not proof. Here is a function that passes and is still wrong:

```plank
fn middle(a: int, b: int) -> int
  requires { 0 <= a and a <= b }
  ensures { a <= result and result <= b }
{
  return (a + b) / 2
}

fn main() {
  print(middle(10, 20))
}
```

```output
15
```

`plank prove` does not try arguments. It works out what the function returns as a formula, and asks a prover called Z3 whether any two numbers at all break the promise:

```
$ plank prove middle.pk
FAIL middle
     middle(1, 9223372036854775807)
     middle.pk:3: middle() ensures this
```

Add 1 to the biggest int there is and it wraps around to the smallest, so the middle comes out negative. This bug sat in the binary search of Java's own library for nine years. Write `a + (b - a) / 2` instead, which never leaves the range, and there is nothing left to find:

```
$ plank prove middle.pk
ok   middle: proved for every input
```

<!-- index: invariant; decreases; loops, proving -->

A loop needs a word from you. The prover cannot run it, since nobody knows how many rounds there will be, so you say what is true at the start of every round. That is an `invariant`. `decreases` is a number that gets smaller each round and never drops below 0, which is why the loop has to end:

```plank
fn sum(n: int) -> int
  requires { n >= 0 and n < 1000000 }
  ensures { result * 2 == n * (n + 1) }
{
  var i = 0
  var total = 0
  while i < n
    invariant { 0 <= i and i <= n }
    invariant { total * 2 == i * (i + 1) }
    decreases { n - i }
  {
    i += 1
    total += i
  }
  return total
}

fn main() {
  print(sum(100))
}
```

```output
5050
```

```
$ plank prove sum.pk
ok   sum: proved for every input
```

Legend has the young Gauss adding 1 to 100 in his head this way. The prover did a million sums at once. Both clauses are also checked as the program runs, so a wrong one stops it: `this invariant does not hold`.

> **Note** `plank prove` needs Z3 (`brew install z3`), and so far it reads functions on ints and bools. It says `skip` and why for the rest, and `plank check` is there for those. The idea comes from Rattle, a language where the proof comes first.

## Result

<!-- index: Result -->

Sometimes failing is a normal answer, not a surprise. Then return a `Result<T>`: `ok(value)` or `err(message)`. A `?` after a call takes the value out, or hands the error straight back to whoever called you:

```plank
fn half(n: int) -> Result<int> {
  if n % 2 != 0 {
    return Result.err("\(n) is odd")
  }
  return Result.ok(n / 2)
}

fn quarter(n: int) -> Result<int> {
  return Result.ok(half(half(n)?)?)
}

fn main() {
  print(quarter(8).value())
  print(quarter(6).error() ?? "fine")
  print(quarter(6).or_else(0))
}
```

```output
2
3 is odd
0
```

> **Note** A rule of thumb: throw for bugs and broken input, return a `Result` when the caller is expected to handle the failure.

## Summary

An optional `T?` is either a value or `nil`, and you must say what happens in both cases. Run-time errors stop the program with a line number unless you catch them with `try`. `Result` makes failure an ordinary answer, and `?` passes it up. Next you will pass functions around as values.

> **Try it yourself**
>
> 1. Write `find(xs, x) -> int?` that returns the index or `nil`.
> 2. Use `??` to print `none` when it finds nothing.
> 3. Wrap a division by zero in `try` and print the message you catch.
