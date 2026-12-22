# 8. Promises

Types catch one kind of mistake. A function can say more about itself than its types do, and Plank can hold it to that.

## Contracts

<!-- index: contracts; requires; ensures; old -->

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

A broken `requires` is the caller's mistake, and a broken `ensures` is the function's own.

## Trying it on made-up arguments

<!-- index: plank check -->

`share` has a bug. Run `plank check` on the file and Plank makes up arguments until something gives:

```
$ plank check share.pk
FAIL share
     share(-2, 4)
     share() ensures this, gave 0 for total = -2, people = 4
```

Nobody thought about a negative total. Dividing rounds toward zero, so the promise was wrong. Add `requires { total >= 0 }` and the check passes.

When a function changes something, `old(x)` in an `ensures` is what `x` was before: `ensures { len(xs) == old(len(xs)) + 1 }`.

## Proving it

<!-- index: plank prove; proofs -->

A pass means that 200 sets of arguments kept the contract. That is good evidence, not proof. Here is a function that passes and is still wrong:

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

## Loops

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

Both clauses are also checked as the program runs, so a wrong one stops it: `this invariant does not hold`.

> **Note** `plank prove` needs Z3 (`brew install z3`), and it reads functions on whole numbers and bools best. Of a list it knows only how long it is. For what it cannot read it says `skip` and why, and there is `plank check`. The idea comes from Rattle, a language where the proof comes first.

With a list it knows one thing, how long it is, and that goes a long way. Plank's own lexer, the part that cuts a program into words, is proved like this. It walks over a list of letters, and these are the promises on the function that finds the end of a piece of text:

```
fn string_end(cs: [str], start: int, line: int) -> int
  requires { start >= 0 and start < len(cs) }
  ensures { result > start + 1 and result <= len(cs) }
```

The end comes after the start and never past the last letter, for every program anyone will ever write. That proof runs each time Plank itself is tested.

A proof can also make a program faster. Every `xs[i]` is checked as the program runs, in case `i` is past the end. `plank build --proved` leaves out the checks it can prove are never needed, and says which ones stay:

```
$ plank build --proved scores.pk
scores.pk: 5 of 6 index checks are proved and gone; still checked on line 12
```

If a line you care about is on that list, tell it what you know: a `requires { len(a) == len(b) }` on the function, or an `invariant { j < i }` on the loop.

## What a function may touch

<!-- index: uses; limits; effects -->

A contract says what comes back. It does not say what the function does on the way: it could delete a file and still return the right number. `uses` closes that door. It names what a function may touch outside the program, and the compiler follows every call to make sure:

```plank
fn tidy(name: str) -> str
  uses { }
  ensures { not (" " in result) }
{
  return name.trim().replace(" ", "-")
}

fn save(name: str, text: str) -> bool
  uses { files }
{
  return write_file("/tmp/" + tidy(name), text)
}

fn main()
  uses { files }
{
  print(tidy("  shop list "))
  print(save("shop list", "nails"))
  print(remove_file("/tmp/shop-list"))
}
```

```output
shop-list
true
true
```

`uses { }` means nothing at all: no files, no `network`, no `shell`, no `input`, no C. If `tidy` had a `run` in it, however deep, this would not build:

```
tidy.pk:2: tidy() says it uses nothing, but it can reach run(); that is shell
```

On `main` it covers the whole program.

> **Try it yourself**
>
> 1. Give `share` the `requires` it needs and run `plank check` until it passes.
> 2. Write `biggest(a, b)` with an `ensures` that says it is one of the two and not less than either. Prove it.
> 3. Take the second `invariant` out of `sum` and run `plank prove`. What does it say, and why?
> 4. Put `uses { }` on a function that prints something it read from a file. Read the error.
