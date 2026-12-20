# 8. Functions as values

<!-- index: functions > as values -->

A function is a value like a number or a string. You can store one in a name, pass it to another function, or return it:

```plank
fn twice(f: fn(int) -> int, x: int) -> int {
  return f(f(x))
}

fn double(n: int) -> int {
  return n * 2
}

fn main() {
  print(twice(double, 5))
  print(twice(fn(x) => x + 3, 1))
}
```

```output
20
7
```

`fn(x) => x + 3` is a closure, a function with no name written right where it is used. `=>` with one expression is the short form. Plank works out the type of `x` from where the closure goes: `twice` says it takes `fn(int) -> int`, so `x` is an `int`.

For more than one line, use a block:

```plank
fn main() {
  let shout = fn(s: str) -> str {
    let loud = s.upper()
    return loud + "!"
  }
  print(shout("plank"))
}
```

```output
PLANK!
```

Give a closure like that a name with `let`, as here, and pass the name. Inside the brackets of a call there is room for one statement and no more.

## Closures remember

<!-- index: closures; lambdas => closures -->

A closure keeps the variables it uses. They are shared, not copied, so the closure sees later changes, and a closure handed out of a function keeps its variables alive:

```plank
fn make_counter() -> fn() -> int {
  var n = 0
  return fn() -> int {
    n += 1
    return n
  }
}

fn main() {
  let next = make_counter()
  next()
  next()
  print(next())
}
```

```output
3
```

How can `n` still exist after `make_counter` has returned? Plank noticed that a closure uses it and put it on the heap instead of the stack. Figure 8-1 shows what `next` really holds.

![A closure is two words: where its code is, and an environment that points at the variables it uses. Three calls take n from 0 to 3.](art/closure.svg)

Call `make_counter` again and you get a second counter with an `n` of its own. The two never affect each other.

Sharing has one trap. A `for` loop has a single loop variable, so closures made inside the loop all share it, and they see whatever it ended up as. Copy it to a `let` inside the loop and each closure gets its own:

```plank
fn main() {
  var shared: [fn() -> int] = []
  var own: [fn() -> int] = []
  for i in 0..3 {
    shared.append(fn() => i)
    let mine = i
    own.append(fn() => mine)
  }
  print(shared.map(fn(f) => f()))
  print(own.map(fn(f) => f()))
}
```

```output
[3, 3, 3]
[0, 1, 2]
```

## Sorting by anything

<!-- index: sorting; lists > sorting -->

Closures are how you tell library functions what you want. Sort people by age:

```plank
struct Person {
  name: str
  age: int
}

fn main() {
  let people = [Person("ada", 36), Person("linus", 28), Person("grace", 85)]
  people.sort(by: fn(a, b) => a.age < b.age)
  print(people.map(fn(p) => p.name))
}
```

```output
["linus", "ada", "grace"]
```

`by:` gets two people and says whether the first goes before the second. Swap the `<` for a `>` and the oldest comes first. `sort` knows nothing about people or ages. It knows how to sort, you know what order means, and the closure is where the two meet.

## A worked example: a password checker

<!-- index: passwords, checking -->

A sign-up form wants to tell people everything that is wrong with their password in one go. You could write one long function with an `if` for each rule. It would work, and it would grow by three lines every time somebody thought of a new rule.

Make the rules data instead. A rule is a message and a function that says whether a password passes:

```plank
struct Rule {
  says: str
  passes: fn(str) -> bool
}

fn at_least(n: int) -> Rule {
  return Rule("use at least \(n) characters", fn(s) => len(s) >= n)
}

fn has(pattern: str, what: str) -> Rule {
  return Rule("add \(what)", fn(s) => s.matches(pattern))
}

fn not_one_of(words: [str]) -> Rule {
  return Rule("pick something less common", fn(s) => not (s.lower() in words))
}

fn problems(password: str, rules: [Rule]) -> [str] {
  var found: [str] = []
  for r in rules {
    let passes = r.passes
    if not passes(password) {
      found.append(r.says)
    }
  }
  return found
}

fn main() {
  let rules = [at_least(8), has("[0-9]", "a number"), has("[A-Z]", "a capital letter"), not_one_of(["password", "letmein"])]
  for p in ["password", "Plank", "Saw4Planks"] {
    let found = problems(p, rules)
    print(p + ":", if found == [] { "fine" } else { found.join(", ") })
  }
}
```

```output
password: add a number, add a capital letter, pick something less common
Plank: use at least 8 characters, add a number
Saw4Planks: fine
```

`at_least(8)` returns a rule whose closure remembers the 8. `has` remembers a pattern. `not_one_of` remembers a whole list. They are small factories, and `main` reads like the policy it enforces. Adding a rule is one more item in the list, and `problems` never changes.

> **Note** `passes` is a field that holds a function, not a method, so take it out with `let passes = r.passes` before you call it. `r.passes(password)` looks for a method of that name and tells you there is none.

## Doing things at once

<!-- index: tasks; parallel; channels; threads -->

A computer has several cores, and so far your programs have used one. `parallel` is `map` on all of them:

```plank
fn collatz(start: int) -> int {
  var n = start
  var steps = 0
  while n != 1 {
    n = if n % 2 == 0 { n / 2 } else { n * 3 + 1 }
    steps += 1
  }
  return steps
}

fn main() {
  let starts: [int] = []
  for i in 1..20000 {
    starts.append(i)
  }
  let steps = parallel(starts, collatz)
  print("longest:", steps.max()!, "steps, from", steps.index_of(steps.max()!)! + 1)
}
```

```output
longest: 278 steps, from 17647
```

The answers come back in the order of the list. Use it when each item takes real work: copying a value to another core and back costs more than adding two numbers.

Under it is `spawn`, which starts a task: a function that runs while the rest of your program goes on. `wait()` gives what it returned. If the task failed, `wait()` fails the same way, so `try` around it works.

Tasks share nothing. Each one gets a copy of every variable it uses, so two of them can never change the same list at the same moment, which is the hardest kind of bug to find in other languages. If you change an outside variable in a task, Plank stops you, because nobody would see the change. To send something while a task is still running, use a channel:

```plank
fn main() {
  let orders = Channel<str>()
  let kitchen = spawn(fn() {
    var made = 0
    for order in orders {
      print("making", order)
      made += 1
    }
    return made
  })
  for order in ["soup", "toast", "tea"] {
    orders.send(order)
  }
  orders.close()
  print("made", kitchen.wait())
}
```

```output
making soup
making toast
making tea
made 3
```

`for order in orders` waits for each value and ends when the channel is closed and empty. Leave out `close()` and the kitchen would wait for ever; Plank sees that nobody is left to send, and says so at the line that is waiting.

## Summary

Functions are values you can store, pass and return. A closure is a function written in place that keeps the variables it uses, even after the function that made it has returned. Keep functions in a struct or a list and your rules become data. Closures are how you tell `sort`, `map` and friends what you want. Next you will talk to files, the shell and the web.

> **Try it yourself**
>
> 1. Write `make_adder(n)` that returns a function adding `n` to its argument.
> 2. Sort a list of words by their length, longest first.
> 3. Change `make_counter` so it takes a step, and make one that counts in tens.
> 4. Add a rule to the password checker that refuses three of the same character in a row.
