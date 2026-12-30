# Plank language reference

Everything the compiler accepts, in one page.

## Stability

From 3.0.0 the language has stopped changing. A program that compiles with 3.0 compiles with every later 3.x and does the same thing. Code written for the first self-hosted Plank still does: CI runs every example and test from then with each new compiler (`tools/compat.py`). The exception is something that should never have been accepted, a bad program that compiled or a proof that passed and should not have. Those are bugs and get fixed.

A fix is 3.0.1 and an addition is 3.1.0.

## Program

A program is a list of functions, structs and enums, and any number of `import "other.pk"` lines, which pull in everything another file defines. Paths are relative to the importing file, and a file is only read once however many times it is imported. Errors and runtime messages name the file they come from. One run lists every mistake, in the order of the file and up to 20, and what only follows from another mistake is left out. A mistake in the syntax hides the rest of its function, struct or enum.

`import "lib/shapes.pk" as shapes` keeps the file's names under its own name instead: `shapes.area_of(k)`, `shapes.Shape("box", shapes.Kind.square(3.0))`, a type written `shapes.Shape`, and `shapes.area_of` as a value. Inside the module nothing changes; it refers to its own names plainly. Two files can then both define `parse`.

A path that starts with `github.com/` is a package: `import "github.com/nulljosh/plank@v3.1.0/examples/lib/money.pk" as money` fetches that file from GitHub the first time, keeps it under `~/.plank/pkg`, and from then on reads it from there. `@tag` pins a tag or branch; without one it is `main`. A file a package imports relatively comes from the same repo. Delete `~/.plank/pkg` to fetch everything again.

A tag or a branch can move. `plank lock main.pk` writes the commit each one stands for now into `plank.lock`, next to the program or wherever the nearest one above it is. Check it in. From then on every build of a program in that folder or below fetches those commits and nothing else, and a package that is not in it is an error. `plank lock --update main.pk` looks them all up again. It needs git.

A program's top level is a list of functions. It needs a `fn main()` with no parameters and no return type. Statements end at the newline. Comments start with `#`.

```
fn add(a: int, b: int) -> int {
  return a + b
}

fn main() {
  print(add(2, 3))
}
```

Parameters can have defaults, and any call can name its arguments. Once one argument has a label, the ones after it need labels too.

```
fn greet(name: str, greeting: str = "hello", times: int = 1) { ... }

greet("plank")
greet("swift", times: 2, greeting: "hi")
```

A default is worked out fresh at every call, so `xs: [int] = []` gives each call its own list. It cannot use the caller's variables.

A function can take type parameters in angle brackets and use them anywhere a type goes. Plank works out what they are from the arguments at each call and compiles that version once.

```
fn first<T>(xs: [T]) -> T {
  return xs[0]
}
fn largest<T>(xs: [T], before: fn(T, T) -> bool) -> T { ... }

first([7, 8])            # T is int
first(["x"])             # T is str
largest(xs, fn(a, b) => a < b)   # the closure's types come from T
```

A type parameter has to appear in some parameter, so the call can pin it down; `fn make<T>() -> T` is an error at the call.

Functions and structs can be declared in any order. A function with a return type must return on every path; the compiler refuses one that can fall off the end.

## Types

| Type | Machine | Literals |
|---|---|---|
| `int` | signed 64-bit | `42`, `0` |
| `u8`, `u16`, `u32` | unsigned, that many bits | `0xFF`, or any `int` literal that fits |
| `i8`, `i16`, `i32` | signed, that many bits | the same, `-5` too |
| `float` | 64-bit double | `3.14`, `2.0`, `1.5e3` |
| `bool` | 1 bit | `true`, `false` |
| `[T]` | list of any type, shared | `[1, 2, 3]`, `["a"]`, `[[1], [2, 3]]` |
| `[K: V]` | dict, shared | `["a": 1]`, `[(3, 4): "knight"]`, `[:]` |
| `T?` | a `T` or `nil` | `nil`, or any `T` |
| `fn(A, B) -> R` | a function or closure | `fn(x: int) => x * 2`, `double` |
| `(A, B)` | a tuple, two or more values of any types | `(1, "one")`, `("ada", 36, true)` |
| `str` | C string, UTF-8 | `"hello\n"`, `"世界"`, `"n is \(n)"` |

String escapes are `\n`, `\t`, `\r`, `\"`, `\\` and `\0`. Anything else after a backslash is an error, except `\(`, which starts an interpolation: `"\(name) has \(len(name)) letters"` drops the value of any expression into the string. Ints, floats and bools turn into text the same way `print` shows them. The expression inside can hold its own strings. A float literal needs digits on both sides of the dot.

`0xF0` is an int in hex, up to sixteen digits. Sixteen are all 64 bits, so `0xFFFFFFFFFFFFFFFF` is -1.

A sized int wraps at its own size: `u8(250) + 10` is 4. `u8(n)` takes any number and wraps it the same way, and `int(x)` gives it back as an `int`. Two of different sizes do not mix, but a plain number takes the size of what is next to it, and one that cannot fit is an error: `let x: u8 = 256`. In memory each takes 8 bytes like everything else; the size is about the arithmetic, and about what C and hardware see.

There are no implicit conversions. `1 + 2.0` is an error. Use `int(x)`, `float(x)` and `str(x)`: float to int truncates, bool to int gives 0 or 1. `int("42")` and `float(" 2.5 ")` read numbers out of text and stop the program with the line number if the text is not one.

## Variables

`let` binds once. `var` can be reassigned. Both infer the type from the value; you can state it with a colon.

```
let name = "plank"
var count: int = 0
count = count + 1
```

`x += 1` is `x = x + 1`. The same goes for `-=`, `*=`, `/=` and `%=`, and `+=` joins strings. In `xs[i] = f()` the right side runs first, so `f` can change `xs`. Ints are 64 bits and wrap around when a result does not fit.

Blocks open a scope. A name cannot be declared twice in the same scope, but an inner block can shadow an outer one.

A `let` at the top of a file is a constant, for every function in it, and for whoever imports it:

```
let word_cap = 350
let long: int = word_cap * 2        # made of others is fine, in any order
```

It is a number, a bool or a str, made from literals, operators and other constants. Its value is worked out where the name is used, so nothing runs before `main` and tasks have nothing to share. For anything else, write a function. There is no `var` at the top of a file.

## Tuples

A tuple groups a few values without naming a struct. Read parts with `.0`, `.1`; take it apart with `let (a, b) = ...`; a function returns several values by returning one.

```
fn divmod(a: int, b: int) -> (int, int) {
  return (a / b, a % b)
}
let (q, r) = divmod(17, 5)   # 3 and 2
let pair = ("ada", 36)
print(pair.0, pair, ((1, 2), 3).0.1)   # ada ("ada", 36) 2
```

Tuples print the way you write them and work in lists, dicts, closures and generics. `d.items()` is a dict as `[(K, V)]` in order, `xs.enumerate()` is `[(int, T)]`, and `zip(xs, ys)` pairs two lists as far as the shorter one goes.

## String tools

```
"a, b ,c".split(",")          # ["a", " b ", "c"]
"the  quick fox".split()      # ["the", "quick", "fox"], on runs of whitespace
["a", "b"].join(" & ")        # "a & b"
"  hi  ".trim()               # "hi"
"Plank".upper(), "Plank".lower()
"plank lang".replace("lang", "compiler")
"plank".find("an")            # 2, an int?, nil when it is not there
"plank".starts_with("pl"), "plank".ends_with("nk")
"héllo"[1]                    # "é", a one-character string
"héllo"[1..3], "héllo"[..2], "héllo"[-2..]
for c in "héllo" { ... }      # one character at a time
"héllo".chars()               # ["h", "é", "l", "l", "o"]
fixed(3.14159, 2)             # "3.14"
```

Regular expressions are POSIX extended, straight from the C library, so `[0-9]+` and `([a-z]+)=([a-z]+)` work and `\d` does not:

```
"plank 1.8".matches("[0-9]+\\.[0-9]+")        # true
"a1b22".find_all("[0-9]+")                  # ["1", "22"]
"key=value".captures("([a-z]+)=([a-z]+)")   # ["key=value", "key", "value"], a [str]?, nil when nothing matches
"a-b_c".replace_all("[-_]", " ")            # "a b c"
```

A pattern that does not compile throws `bad pattern ...`. Indexes and lengths count characters, not bytes. Strings never change in place; every tool returns a new one. `upper` and `lower` change ASCII letters and leave the rest alone.

## Lists

A list holds one type. Write the type as `[int]`, `[str]`, `[[float]]`. An empty list needs its type spelled out once: `let xs: [int] = []`.

```
let xs = [3, 1, 4]
xs.append(1)        # [3, 1, 4, 1]
print(xs[0], xs[-1]) # 3 1, negative counts from the end
xs[1] += 10         # [3, 11, 4, 1]
let last = xs.pop() # 1
print(len(xs), xs)  # 3 [3, 11, 4]
for x in xs {
  print(x)
}
```

Lists are shared, like Python's: pass one to a function and the function sees and changes the same list. `let` stops the name from pointing at a new list, not the list from changing. An index past either end stops the program with the line number. `print` and `str` show lists the way you would type them, strings in quotes. Lines can break freely inside `[ ]`. `xs[1..3]` is a new list of items 1 and 2; either end can be left off, negative ends count from the back, and ends past the list are clamped, so a slice never stops the program. `xs + ys` is a new list with the items of both, and `xs += ys` puts that in `xs`.

## Dicts

A dict maps keys of one type to values of one type, and remembers the order keys went in, like Python's. A key can be anything `==` can compare: tuples, structs, enums, lists, optionals. Not functions, channels or tasks. Two keys are the same when they are equal. A dict keeps its own copy of a key that could change, so changing the struct you put in changes nothing in the dict.

```
let ages = ["ada": 36, "linus": 28]
ages["grace"] = 85              # add or replace
ages["linus"] += 1
print(ages["ada"])              # 36
print("bob" in ages)            # false
print(ages.get("bob", 0))       # 0, the default when the key is missing
ages.remove("ada")
for name in ages {              # keys, in the order they went in
  print(name, ages[name])
}
print(ages.keys(), ages.values(), len(ages))
```

Reading a key that is not there stops the program and names the key; use `in` or `get` when it might be missing. An empty dict is `[:]` and needs its type once: `let d: [str: int] = [:]`. Dicts are shared like lists.

`in` also works on lists, `3 in [1, 2, 3]`, and strings, `"lan" in "plank"`.

## Sets

`Set<T>` holds each value once, whatever could be a dict's key, in the order it first arrived. It is written in Plank itself and compiled in when a program mentions it.

```
let a = set_of([3, 1, 2, 3])     # Set[3, 1, 2]
a.add(9)
a.remove(1)
print(2 in a, len(a), a.items())  # true 3 [3, 2, 9]
for x in a { ... }
a.union(b), a.intersect(b), a.minus(b), a.text()
```

## Structs

A struct groups named fields and the functions that work on them. Names start with a capital letter.

```
struct Account {
  owner: str
  balance: int = 0

  fn deposit(amount: int) {
    self.balance += amount
  }
}

let a = Account(owner: "josh")  # or Account("josh", 0)
a.deposit(50)
print(a.balance, a)  # 50 Account(owner: "josh", balance: 50)
```

A struct can take type parameters too: `struct Stack<T> { items: [T] = [] ... }`. Use it as `Stack<int>()`, or let the fields say what `T` is: `Stack(items: [1, 2])`. Methods see `T` like any type, and a method can return another instance, `fn flipped() -> Pair<B, A>`. Each distinct `Stack<...>` is its own type and prints with its parameters.

Build one by calling its name with the fields in order or by label; fields with a default can be left out. Methods get `self` without asking for it and reach fields through `self.x`. Like lists, structs are shared: a function that changes `p.x` changes it for everyone holding `p`, and `let` only fixes which struct the name points at. `print` and `str` show a struct the way you would build it.

## Enums and match

An enum is one of a fixed set of cases, and a case can carry values. Methods work the same as on structs.

```
enum Shape {
  circle(r: float)
  rect(w: float, h: float)
  dot

  fn area() -> float {
    match self {
      .circle(r) { return 3.14159 * r * r }
      .rect(w, h) { return w * h }
      .dot { return 0.0 }
    }
  }
}

let s = Shape.rect(w: 2.0, h: 3.0)   # a case with values is built like a struct
print(s, s.area())                    # rect(w: 2, h: 3) 6
let d = Shape.dot                     # a case without values needs no ()
```

`match` picks the first arm that fits. On an enum, each arm names cases with a leading dot and can bind the carried values to new names. The compiler refuses a match that forgets a case, and one with an `else` that can never run. On ints, floats, bools and strings, arms list constants, several to an arm with commas, and `else` catches the rest. `==` compares enums whose cases carry nothing; for the rest, use `match`. Enums are shared and print as their case.

## Traits

A trait is a list of methods a type can promise to have. An `impl` keeps the promise for one type.

```
trait Shape {
  fn area() -> float
  fn name() -> str

  fn describe() -> str {       # has a body, so every Shape gets it
    return "\(self.name()) of \(self.area())"
  }
}

impl Shape for Square {
  fn area() -> float {
    return self.side * self.side
  }

  fn name() -> str {
    return "square"
  }
}

fn total<T: Shape>(xs: [T]) -> float {    # any type with an impl of Shape
  var sum = 0.0
  for x in xs {
    sum += x.area()
  }
  return sum
}
```

An impl writes every method the trait gave no body, with the same parameters and result, and may write its own of one that has a body. It cannot add others; those go in the type. `Self` in a trait is the type the impl is for, so `fn beats(other: Self) -> bool` takes a Square in the impl for Square. A type can have impls of many traits. Structs, enums and generic types (`impl Named for Box<T>`) can have them, and so can `int`, `float`, `bool` and `str`: after `impl Doubled for int`, `4.twice()` works. An impl can be in any file that sees both the trait and the type, and a trait from a module is `shapes.Shape`.

`<T: Shape>` on a function or a type says T must have an impl of Shape; `<T: Shape + Named>` asks for both. It is checked where the function is called, with the real type: `total() takes a Shape, and int is not one; write impl Shape for int`. A trait is not a type, so `x: Shape` is refused and a list holds one kind of Shape at a time. As with any generic, Plank compiles a version for each type, so a trait costs nothing when the program runs.

A contract on a trait's method holds for every impl of it:

```
trait Counter {
  fn next() -> int
    ensures { result > old(self.peek()) }
  fn peek() -> int
}
```

`trait` and `impl` are ordinary names everywhere else. Traits come from Rust.

## Optionals

`int?` is an int or `nil`. Any type can be optional, and a plain value goes wherever its optional is expected. Nothing else can be `nil`, so a plain `int` is always there.

```
fn find(xs: [str], want: str) -> int? {
  for i in 0..len(xs) {
    if xs[i] == want { return i }
  }
  return nil
}

if let i = find(names, "ada") {   # i is a plain int in here
  print(i)
} else {
  print("not found")
}
let i = find(names, "bob") ?? -1  # the value, or the fallback
let j = find(names, "ada")!       # the value, or stop the program with the line number
print(find(names, "x") == nil)    # true
```

`p?.next?.val` reads through optionals: the result is `nil` as soon as any link is, and otherwise the value as an optional. It works on methods too, `p?.describe()`. You cannot do math on an `int?` until you take the value out, and the error says how. The fallback after `??` only runs when it is needed. `d.get(k)` with one argument gives a `V?`. Optionals print as their value or `nil`. A struct field like `next: Node? = nil` is how you build a linked list.

## Functions as values

A function is a value like any other. Write one inline with `fn`, with a block body, or with `=>` and a single expression whose type Plank works out.

```
let add = fn(a: int, b: int) => a + b
let shout = fn(s: str) -> str {
  return s + "!"
}
fn twice(f: fn(int) -> int, x: int) -> int {
  return f(f(x))
}
print(twice(fn(x) => x + 3, 1))   # 7; x is an int because twice says so
print(twice(double, 5))            # a named function works too
```

A block body needs no `->`: Plank reads the return type from the first `return`, and a body with no `return` is void. Parameter types can be left off whenever the place the function goes already says them: arguments, `let` with a type, `return`, and the list methods below. A closure keeps the variables it uses, shared, not copied: change the variable later and the closure sees it, and a closure returned from a function keeps its variables alive.

```
fn make_counter() -> fn() -> int {
  var n = 0
  return fn() -> int {
    n += 1
    return n
  }
}
```

Lists also have `first()` and `last()` (a `T?`, `nil` when empty), `index_of(x)` (an `int?`), `insert(i, x)`, `remove_at(i)`, `reverse()` in place and `reversed()` as a copy, `sum()` for numbers, and `min()` and `max()` for numbers and strings, a `T?`.

Lists take functions: `xs.map(fn(x) => x * 2)`, `xs.filter(fn(x) => x > 0)`, `xs.reduce(0, fn(acc, x) => acc + x)`. `xs.sort()` sorts ints, floats and strings in place and `xs.sorted()` returns a sorted copy; both take `by: fn(a, b) => a.age < b.age` for anything else, where the function says whether `a` goes first. Sorting is stable.

A function that returns an optional is `fn(int) -> int?`. A function that may itself be `nil` is `(fn(int) -> int)?`.

## Tasks

```
let t = spawn(fn() => fib(40))             # runs while the program goes on
print(t.wait())                            # what it returned
let sizes = parallel(urls, fn(u) => len(http("GET", u, "", [])))   # map, on every core, in order

let found = Channel<str>()                 # Channel<str>(10) makes send() wait while 10 are waiting
found.send("a")
found.close()
for word in found { ... }                  # until it is closed and empty
found.receive()                            # a str?, nil once it is closed and empty
```

`spawn` takes a function with no parameters and gives a `Task<T>`. Tasks share no memory. A task gets a copy of every variable its function uses, `wait()` gives a copy of what it returned, and `send` sends a copy. A copy keeps its shape: one struct in two places is still one struct. Channels and tasks are the exception, both sides hold the same one. Changing an outside variable inside `spawn(fn() ...)` or `parallel(xs, fn(x) ...)` does not compile, since nobody would see it.

An error in a task stops that task. `wait()` throws it again, with the line it came from. An error nobody waited for is printed when the program ends, which then exits 1; `t.ignore()` turns that off for one task. `main` ending does not end the others: the program is over when every task is done, or when those left are waiting for something that can never come. `exit()` ends it at once.

When `main` waits and no task is left that could wake it, that is an error at the line that waits, not a hang. `cores()` is how many tasks can truly run at once. More than that take turns, and past 1,000 `spawn` waits for one to end.

## Operators

`==` and `!=` look inside: two lists are equal when their items are, dicts when they hold the same keys and values in any order, tuples and structs part by part, enums when the case and its values match, optionals when both are `nil` or both hold equal values. `xs == []` asks whether a list is empty. `in` and `index_of` use the same rule. Closures compare by identity.

From loosest to tightest: `or`, `and`, `not`, comparisons (`== != < > <= >=` and `in`), `??`, `+ -`, `* / %`, unary `-`. `and` and `or` short-circuit. Integer `/` and `%` by zero stop the program with the line number, or land in the nearest `catch`; floats follow IEEE and give infinity. Integer `/` truncates toward zero and `%` follows the sign of the left operand. Floats support all of these too. Strings join with `+` and compare with all six comparisons, alphabetically by byte. Bools compare with `==` and `!=` only.

## Control flow

```
if x < 0 {
  print("negative")
} else if x == 0 {
  print("zero")
} else {
  print("positive")
}

while running {
  if done { break }
  if skip { continue }
}

for i in 0..10 {   # 0 through 9, the bounds are evaluated once
  print(i)
}
```

`for x in xs` walks a list from the front; `for i, x in xs` gives the index too, `for k, v in d` the key and value of a dict, `for i, c in s` the characters of a string with their positions. `while let top = stack.last() { ... }` keeps going while the optional has a value, with the value bound inside. `if` is also a value: `let size = if n > 100 { "big" } else if n > 5 { "medium" } else { "small" }`. Each branch holds one expression, both sides need the same type, and `nil` on one side makes the result an optional. `if let` works there too: `let label = if let top = s.peek() { "top is \(top)" } else { "empty" }`. So does `match`, with one expression per arm: `let word = match light { .red { "stop" } .green, .yellow { "go" } }`, and the same rule that every case is covered.

Conditions must be `bool`. The `for` variable is an `int` and is a `let` inside the body. `else` can sit on the same line as the closing brace or on the next one. A `while true` with no `break` counts as never finishing, so a function can end with one and still satisfy the return check.

## Built-ins

| Call | Does |
|---|---|
| `print(a, b, ...)` | Prints its arguments separated by spaces, then a newline. `print()` is a blank line. |
| `warn(a, b, ...)` | `print`, but to the error stream, so it stays out of a pipe or a file. |
| `str(x)`, `int(x)`, `float(x)` | Convert, see Types. |
| `char(n)`, `code(s)` | A character by its Unicode number, and the number of the first character: `char(0x2014)`, `code("A")` is 65. |
| `len(x)` | Items in a list, or characters in a string, so `len("世界")` is 2. |
| `input(prompt)` | Prints the optional prompt, reads one line, drops the newline. Empty at end of input. |
| `min(a, b)`, `max(a, b)`, `abs(x)` | Two ints or two floats in, the same type out. |
| `sqrt`, `floor`, `ceil`, `round`, `pow(x, y)` | Float math from libm. |
| `fixed(x, digits)` | A float as text with that many digits after the point. |
| `args()` | The command-line arguments after the program: `plank run tool.pk a b` gives `["a", "b"]`. |
| `read_file(path)` | The whole file as a `str?`, `nil` if it cannot be read. |
| `write_file(path, text)` | Writes the file, `true` if it worked. |
| `read_stdin()` | Everything on standard input, as one string. |
| `env(name)` | An environment variable as a `str?`. |
| `random(lo, hi)`, `random()` | An int from `lo` to `hi` inclusive, or a float from 0 up to 1. Different each run, unless `PLANK_SEED` is set to a number. |
| `time()` | Seconds since 1970 as a float, good for timing. |
| `sleep(seconds)` | Waits that long, a float. |
| `clock()`, `clock(fmt)`, `clock(fmt, at)` | The local time as text, `2026-10-01 18:30:00`, in any `strftime` layout, or for another moment `at` in seconds since 1970. |
| `parse_time(text)`, `parse_time(text, layout)` | Text to seconds since 1970 as a `float?`, by `%Y-%m-%d` or any `strptime` layout; `nil` when it does not fit. A day is `86400.0`, so dates add and subtract. |
| `exists(path)`, `is_dir(path)` | Whether something is there, and whether it is a folder. |
| `list_dir(path)` | The names inside a folder, sorted; empty when it cannot be read. |
| `mkdir(path)`, `remove_file(path)` | Make a folder, or delete a file; `true` when it worked. |
| `append_file(path, text)` | Adds to the end of a file, creating it if needed. |
| `cwd()` | The current folder. |
| `url_encode(s)` | `a b/c` as `a%20b%2Fc`, for building URLs. |
| `exit(code)` | Stops the program with that exit code. |
| `run(cmd)` | Runs a shell command, returns its output; `status()` has the exit code right after. |
| `quote(s)` | Shell-quotes one argument, so `run("ls " + quote(name))` is safe with any name. |
| `http(method, url, body?, headers?)` | Sends the request (through curl), returns the body; `status()` has the HTTP code, or a non-zero curl code if it never connected. |
| `json_parse(text)` | Text to a `Json` value, or a throw naming what was wrong. |
| `json_quote(s)` | A string as a JSON string literal. |
| `bit_and(a, b)`, `bit_or(a, b)`, `bit_xor(a, b)`, `bit_not(a)` | The bits of two ints of one type, or of one. |
| `shift_left(a, by)`, `shift_right(a, by)` | Bits moved up or down. `by` is 0 to 63, or the program stops. A number below 0 stays below 0 on the way down. |
| `assert(cond, message)` | Stops the program, or lands in the nearest `catch`, when `cond` is false. The message is optional. |

Floats print with 15 significant digits, so `0.1 + 0.2` shows `0.3` and `1.0 / 3.0` shows `0.333333333333333`. `print`, `str`, `int`, `float`, `len` and `input` are reserved. The math names are not: define your own `sqrt` and yours wins.

## C functions

`extern fn` names a C function and its types; Plank calls it directly. `int` is a C `long long`, `float` a `double`, `bool` an `int`, `str` a `char *`, and `u8` to `i32` are `uint8_t` to `int32_t`. Anything in libc or libm is there already; for another library set `PLANK_LIBS="-lfoo"` when you build.

```
extern fn strlen(s: str) -> int
extern fn getpid() -> int
print(strlen("héllo"), getpid() > 0)   # 6 true
```

A name the linker cannot find is an error that says so.

## With nothing underneath

`plank build --bare port.pk` makes `port.o`, an object file with no runtime in it: for a kernel, a driver, a chip with no system, or a C program. `--target aarch64-none-elf` builds it for another machine, by any name clang knows.

```
fn uart_put(base: int, byte: u8) -> bool
  requires { base != 0 }
  uses { memory }
{
  var looks = 0
  unsafe {
    while bit_and(peek_u32(base + 0x18), 0x20) != 0
      invariant { looks >= 0 and looks <= 1000000 }
      decreases { 1000000 - looks }
    {
      if looks == 1000000 { return false }
      looks += 1
    }
    poke_u32(base, u32(byte))
  }
  return true
}
```

`peek_u8(address)` and `poke_u8(address, value)`, and the same for `u16`, `u32`, `i8`, `i16` and `i32`, read and write raw memory. Each is one access of exactly that size, never left out and never moved past another. Nothing checks the address, so they only work inside `unsafe { }`, and a function that says what it `uses` has to say `memory`. They work in an ordinary program too, on memory that C gave it.

- Every function in the file that takes and gives back numbers, bools and strs can be called from C by its own name. `main` is left out, so it can hold the tests.
- There is nothing to make memory with, so what needs it does not compile: structs, lists, dicts, tuples, closures, `try`, and text put together as the program runs. `print` and the files are gone too. A text that is there from the start can be passed to C.
- When a `requires`, an `assert`, an `invariant` or a division goes wrong, the program calls `void plank_panic(const char *file, long long line, const char *why)`, which you write and which must not return.
- An `ensures` is not checked as it runs. `plank prove` is for that.
- The object needs only `plank_panic` and what you name with `extern fn`. On a 32-bit machine dividing an `int` also takes `__divdi3`, as it does in C. It never touches the float registers on its own.

The whole driver, with its tests, is [tests/native/uart.pk](https://github.com/nulljosh/plank/blob/main/tests/native/uart.pk). `plank prove` shows that its baud rate is the nearest one and that a port that is not there cannot hang the kernel.

## In a page

`plank build game.pk -o game.wasm` writes WebAssembly, for a browser or for Node. It needs no clang: a name that ends in `.wasm` is all it takes. The program runs over the C runtime, which is on the site next to the few lines of JavaScript that start the two:

```
import { run } from "https://plank.jaybulb.com/live/plank.js"

const get = async at => new Uint8Array(await (await fetch(at)).arrayBuffer())
const text = new TextDecoder()
await run(await get("https://plank.jaybulb.com/live/runtime.wasm"), await get("game.wasm"), {
  out: (fd, bytes) => console.log(text.decode(bytes)),
})
```

`run` gives back the exit code. It also takes `args`, `stdin` as bytes, and `files`, a `Map` of path to bytes that the program reads and writes. Start it in a worker if the program may run long, so the page stays awake.

Everything works as it does in a binary except what a page does not have. `run` and `http` give an error text and the status 127, `spawn` and `parallel` stop with an error, and the only `extern fn`s are the few in libc that Plank itself uses. Nothing is freed until the program ends, and it can take 1 GB.

## Catching errors

Anything that would stop the program at run time can be caught: an index out of range, a missing dict key, `int("x")`, `nil!`, `pop()` on an empty list, and your own `throw`.

```
fn parse_age(text: str) -> int {
  let n = int(text)
  if n < 0 { throw "\(n) is not an age" }
  return n
}

try {
  print(parse_age(input("age? ")))
} catch err {
  print("no good:", err)   # err is the message, a str
}
```

`throw` takes a str. A `try` can hold `return`, `break` and `continue`, and tries nest: a throw inside a `catch` goes to the next `try` out. An error nobody catches stops the program with the file, line and message, exit code 1.

## Contracts

A function can say what it needs and what it promises, between its signature and its body.

```
fn divide(a: int, b: int) -> int
  requires { b != 0 }
  ensures { result * b + a % b == a }
{
  return a / b
}
```

Each clause holds one bool expression, and there can be any number of them. `requires` is checked when the function is called, and sees the parameters. `ensures` is checked when it returns, whichever `return` that was, and also sees `result`, the value coming back. In an `ensures`, `old(x)` is what `x` was before the body ran: `ensures { self.balance == old(self.balance) - amount }`. Lists, dicts and structs are shared, so `old(xs)` is the same list after the change; ask for the part you need, `old(len(xs))`. `old` cannot be used inside a closure.

A broken clause is an ordinary error, so `try` catches it. It names the clause's line and the plain arguments: `divide() requires this, got a = 1, b = 0`. A throw out of the body skips the `ensures`. Contracts work on functions, methods and generics, not on `extern fn`. `requires`, `ensures` and `old` are ordinary names everywhere else.

`plank check file.pk` calls every function in the file that has a contract with 200 sets of random arguments that meet its `requires`, small ones first, or near the number when a `requires` says `n >= 1600`, and shows the first set that breaks anything: an `ensures`, the `requires` of something it calls, an index, a division. It exits 1 if it found one. It can make up ints, floats, bools, strings, lists, dicts, optionals and structs of those. A method is called on a made-up struct, whose fields can hold anything, so its `requires` has to say what it counts on. A generic function is tried with int and with str. It skips, and says so: functions that take anything else, a type a generic function does not compile for, and functions that can reach files, the shell, the network, the terminal or C. The arguments are the same every time, so a check that passes keeps passing until the code changes; set `PLANK_SEED` to another number to try different ones. A pass means nothing broke in 200 tries. It is not a proof.

`plank prove file.pk` is. It shows that a function keeps its contract for every argument that meets its `requires`: each `ensures` holds, whatever it calls gets what that `requires`, nothing divides by zero, no `assert` fails and no `throw` is reached. It needs [Z3](https://github.com/Z3Prover/z3) installed (`brew install z3`, `apt install z3`). Each function gets one of four answers:

- `ok`: proved. It says `proved for every input it finishes on` if the function has a `while` or calls itself with no `decreases` to show that it ends, or has lists or text in it.
- `FAIL`: arguments that break it, and the line that breaks. They are real, so calling it with them goes wrong.
- `open`: not settled. Z3 ran out of time (10 seconds a question), or it holds only if another function keeps a contract that is not proved, or an invariant says too little.
- `skip`: outside what it can read, with the reason.

It reads ints of every size and bools: `let` and `var`, `if`, `while`, `for` over a range, `match` on numbers and bools, arithmetic, the bit functions, `abs`, `min`, `max`, `assert`, `print`, and calls to other such functions, in this file or an imported one. What `peek` reads and what an `extern fn` gives back can be anything of its type, so a proof holds whatever the hardware does. That C changes nothing it was not given is taken on trust. It does not read methods, generics or floats. Lists and text are below. An int is 64 bits and wraps, as it does when the program runs, so `(a + b) / 2` is not proved to be between `a` and `b`. A function with a contract is known by that contract alone; one without is walked into. It exits 0 only when every contract in the file is proved.

`plank prove --cert proofs/ file.pk` also writes down the evidence: one `.smt2` file for each function it proved, holding every question it asked that came back `unsat`. Anyone with a solver can ask them again without Plank: `z3 proofs/file.divide.smt2` should print `unsat` and nothing else. That checks Z3's answers, not that Plank asked the right questions; [TRUST.md](TRUST.md) says what is taken on trust.

### Lists

A function with lists or text in it is read another way: Plank follows its numbers and how long each list is, and anything else could be anything. That is enough to show that a scanner stays inside its text, or that two lists stay as long as each other:

```
fn halves(xs: [int]) -> ([int], [int])
  ensures { len(result.0) == len(result.1) }
{
  let low: [int] = []
  let high: [int] = []
  for i in 0..len(xs)
    invariant { len(low) == len(high) }
  {
    low.append(xs[i] / 2)
    high.append(xs[i] - xs[i] / 2)
  }
  return (low, high)
}
```

The answer is then `proved for every input it finishes on`: one that throws does not finish, and a function may throw. An index that is not proved is still checked as the program runs, and the answer says on which line. There is no `FAIL`, only `open`, since what looks like a way to break it may depend on something Plank does not follow. Two names can be the same list, so when one grows, nothing is known about how long the others are, unless it is a list the function made and never gave another name.

The clauses come from [Rattle](https://github.com/anthropics/rattle), which proves them before the program runs. Plank checks them while it runs, and proves the ones it can when you ask.

## Loops that prove

A loop is known by what stays true in it. `invariant` says that, and `decreases` says why it ends. They go between the head of a `while`, or of a `for` over a range, and its `{`:

```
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
```

An `invariant` holds before the first round, after each round, and so when the loop is done. In a `for`, `i` is the round that comes next, and the end of the range once it is over. It need not hold after a `break`. `decreases` is an int that is never below 0 when a round starts, and smaller than the round before. A `while` can have one; a `for` over a range always ends and takes none.

Both are checked while the program runs: `this invariant does not hold`, `this decreases did not get smaller: 2, then 2`. `plank prove` shows them for every input instead. All it knows about a loop is its invariants and that its condition is false at the end, so an `open` that points at a loop usually wants a stronger `invariant`.

`decreases` also goes on a function that calls itself, beside `requires` and `ensures`: each call has to be for less than the one it came from. Only `plank prove` looks at it there; it is not checked as the program runs. When everything a function does is shown to end, the answer is `proved for every input`, and that includes that it finishes.

`invariant` and `decreases` are ordinary names everywhere else.

## Proved indexes

Every `xs[i]` is checked while the program runs. `plank build --proved file.pk` asks Z3 which of them can never be out of range, and leaves those checks out:

```
fn dot(a: [int], b: [int]) -> int
  requires { len(a) == len(b) }
{
  var sum = 0
  for i in 0..len(a) {
    sum += a[i] * b[i]
  }
  return sum
}
```

`a[i]` needs no help. `b[i]` is proved because of the `requires`, which is still checked once, when `dot` is called. It says what it did: `dot.pk: 2 of 2 index checks are proved and gone`, and the lines where a check stays. Those behave as ever, so the program does the same thing with `--proved` as without, only sooner.

It follows the length of every list a function has a name for, through `if`, loops, `append`, `insert`, `pop`, `remove_at` and calls. Two names can be the same list, so when one list may have changed its length, nothing is known about the others either. An `invariant` can tell it what it cannot see, `invariant { j >= -1 and j < i }`, and one that is proved is left out of the program too. It knows nothing about a list inside a struct, a dict or another list, and it leaves a generic function as it is. A variable that a closure changes can be anything. An index below 0, which counts from the end, stays checked. It needs Z3, and does not go with `--bare` or `.wasm`.

## What a function may touch

`uses` goes with `requires` and `ensures`, and names what a function may reach outside the program. The compiler holds it to that.

```
fn load(path: str) -> [str]
  uses { files }
{
  return (read_file(path) ?? "").split("\n")
}

fn total(prices: [float]) -> float
  uses { }
{
  return prices.sum()
}
```

There are six: `files` (reading, writing, listing, `exists`), `network` (`http`), `shell` (`run`), `input` (`input`, `read_stdin`), `memory` (`peek_u8` and the rest) and `c` (any `extern fn`). `uses { }` is a function that touches none of them. It covers everything the function can reach: what it calls, what that calls, and its closures, tasks, methods and defaults. When it does not hold, the program does not compile, and the message shows the way there: `total() says it uses nothing, but it can reach http(), by way of rate(); that is network`.

Without a `uses`, a function may do anything, and nothing has to say so. On `main` it covers the whole program. On a trait's method it holds for every impl. A closure counts for the function that wrote it, not for the one it is handed to. `print`, `env`, `args`, `cwd`, `status`, the clock, `random`, `sleep` and `exit` need no leave. A generic function is checked for each type it is used with. `uses` is an ordinary name everywhere else.

It says what the code can reach, not what it will do: a function with `uses { files }` may touch any file.

## Functions in English

A function whose body is only text is written in English. Each line of the body is a string, and there can be any number of them:

```
fn slug(title: str) -> str
  ensures { not (" " in result) }
{
  "Lowercase the title and turn every run of spaces into one dash."
  "Drop anything that isn't a letter, a digit or a dash."
}
```

`plank write main.pk` gives every such function its Plank, in that file and in the ones it imports. It asks a model, checks the answer, and saves it in `main.written.pk` next to `main.pk`, under the English it was made from. Read it and check it in. `run`, `build`, `test` and everything else only ever read that file. They never ask a model, so the same source always makes the same program, and building it needs no key and no network.

An answer is saved when it compiles, has exactly the name, parameters and result you gave it, and keeps its contract. Otherwise the model gets the error and tries again, four times in all; after that nothing is saved and `plank write` exits 1.

When a function takes and gives back only ints and bools, keeping its contract means `plank prove` shows it, for every argument, and that the function finishes. The model writes what the proof needs along with the code, an `invariant` and a `decreases` for its loops; the prover decides. That takes Z3. What cannot be proved is not kept, so if the contract is too much to prove, or the English is a job for a list or a file, use `plank write --checked`, which settles for what follows.

```
fn root(n: int) -> int
  requires { n >= 0 and n < 1000000 }
  ensures { result * result <= n and (result + 1) * (result + 1) > n }
{
  "The whole part of the square root of n."
}
```

Any other function with a contract has to keep it on the random arguments `plank check` would try. `plank write` says which of the two it was. Only contracts in the file you name are tried this way, and never on a function that can reach files, the shell, the network, the terminal or C; `plank write` points those out, so read them before you run them. A contract is the best way to say what you mean.

- Change the English or the signature and the old Plank no longer counts: building stops and says to run `plank write`. It only asks for what is missing or changed.
- You can edit the Plank in `main.written.pk`. It stays until the English changes, and the next `plank write` points out one that is no longer proved. Delete a function there to have it written again.
- A package with functions in English has to bring its `.written.pk`.
- Methods cannot be in English. `plank test` does not run `.written.pk` files.

### In another language

A body can also be code in another language, between a line with ``` and the name of the language and a line with ```:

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

fn last_two(xs: [str]) -> [str] {
  "This, but the last two."
  ```python
  def tail(xs):
      return xs[-10:]
  ```
}
````

Any language the model knows will do, `markdown` too, and sentences can go before, between and after. The code is the inside of the function, with its parameters by their names, or a whole function. It is part of what the function says, so changing it means `plank write` again. Its indent is that of the first ```, and `plank fmt` moves the block and leaves the code alone. A block is all a function has: it cannot go between lines of Plank.

When the body is one block of C and nothing else, the C is also run. `plank write` builds it with clang, calls it and the new Plank with the same 200 random arguments, and keeps the Plank only if every answer is the same. That works for functions of `int`, `float`, `bool` and `str`, which the C sees as `long long`, `double`, `_Bool` and `const char *`, and not for C that opens files or starts programs. Text is tried with ASCII letters only, since C counts bytes and Plank counts letters. `plank write` says so when it could not compare. The C runs on your computer, so read it first when it is not your own. The program you build has none of the C in it.

A Markdown file can be a program: `plank run notes.md`. Its Plank is what stands in blocks that start with ```plank, in order, and the rest is for people. Start and end one with four marks if there is a block inside it. `build`, `check`, `prove` and `write` take one too.

The model is Anthropic's, with the key in `ANTHROPIC_API_KEY`; `PLANK_MODEL` picks another one by name. Or set `PLANK_WRITER` to any command that reads a question and prints an answer, such as `claude -p` or a script that asks a model on your own machine. It is sent the English, the function's first line and contracts, and from the rest of your program the types, with their methods, and the first line of each function with the comment above it. The bodies of those functions are not sent.

## JSON

Every program has the `Json` enum: `null`, `bool(b)`, `number(n)`, `string(s)`, `array(items)`, `object(fields)`. Build one by hand or with `json_parse`, read it with `match` or with the helpers, and turn it back into text with `.text()`.

```
let doc = json_parse("{\"name\": \"plank\", \"tags\": [\"small\"], \"stars\": 42}")
doc.get("name").str()        # "plank"; get throws if the key is missing
doc.get("stars").int()       # 42; also .num() for a float, .truth() for a bool
doc.get("tags").at(0).str()  # "small"; .items() is the list, .keys() the object's keys
Json.object(["ok": Json.bool(true)]).text()   # {"ok":true}
```

Numbers are floats, as in JSON itself. Object keys keep the order they came in. Bad input throws `bad JSON: ...` with a reason.

## Memory

You never free anything. A collector runs now and then, finds every list, dict, string, struct, enum and closure the program can still reach, and frees the rest. It never moves anything. Set `PLANK_GC=4000` in the environment to collect every 4,000 bytes instead, which is how the test suite shakes out bugs.

## One owner

Some things have to end at a known moment: a file is closed, a lock is let go, a big buffer goes back. An `own struct` does. Every value of one has a single owner, and when the owner is done, at the closing brace, `drop()` runs and the memory is free. The collector never hears of it.

```
own struct File {
  name: str
  size: int = 0

  fn drop() {
    print("closed \(self.name)")
  }
}

fn look(f: File) -> int { return f.size }        # borrows it
fn eat(f: own File) { print("ate \(f.name)") }   # takes it for good

fn main() {
  let a = File("a", 3)
  print(look(a))   # 3, and a is still here
  eat(a)           # ate a, closed a
  print(a.name)    # does not compile: 'a' was given away on line 16
}
```

- `let b = a`, `return a`, a field of another own struct and a parameter that says `own` all move the value. After that the old name is empty, and using it does not compile. If it was given away on one side of an `if`, it counts as gone after it.
- Any other parameter borrows, and so does calling a method. The function can read it and change its fields, but cannot keep it, return it or give it away.
- One call cannot get the same value twice, since it could change one under the other: `swap(a, a)` does not compile.
- It is dropped once, on every way out: the end of the block, `return`, `break`, `continue`, a new value in the same `var`, and a `throw` that jumps over it. Later ones go first, and a struct goes before what it holds. A value that never got a name goes at the end of its line. `exit()` drops nothing.
- Only a variable or a field of another own struct can hold one. Lists, dicts, tuples, optionals, enums, closures and channels cannot, because then nobody could say who the owner is. So two tasks can never have the same one.
- `drop()` is optional, takes nothing, and cannot be called by hand. If it throws, what the struct held is left to the collector and is not dropped. What an own struct holds that is not one, like a `str` or a list, stays with the collector.
- An own struct can take type parameters and have an `impl`. A function with an `ensures` cannot take one yet.

Everything else in the program works as before, and nothing has to be an own struct.

## Results

When an error is part of the answer rather than a surprise, return a `Result<T>`: `ok(value)` or `err(message)`. `?` after a `Result` takes the value out, or returns that error from the function you are in, which must return a `Result` too. `attempt(fn() => ...)` runs a closure and turns a throw into an `err`.

```
fn half(n: int) -> Result<int> {
  if n % 2 != 0 { return Result.err("\(n) is odd") }
  return Result.ok(n / 2)
}
fn quarter(n: int) -> Result<int> {
  return Result.ok(half(half(n)?)?)   # the first err comes straight back
}
quarter(8).value()      # 2; value() throws the message on an err
quarter(6).error()      # "3 is odd", a str?
quarter(6).or_else(0)   # 0
quarter(8).is_ok()      # true
match quarter(6) { .ok(v) { ... } .err(m) { ... } }
```

`Result` is an enum written in Plank with a type parameter, and you can write your own: `enum Maybe<T> { some(v: T) none }`, used as `Maybe<int>.none` or `Maybe.some(5)`, with methods like any enum.

## Errors

Every error names the file and line:

```
fib.pk:3: 'x' is a let, use var to reassign it
```

Exit code 1 is a Plank error, at compile time or a runtime one like a bad `int("x")`, 2 is a missing file, anything else is what your program returned.

## AI (lib/ai.pk)

`import "lib/ai.pk" as ai` makes a model scriptable. It is a plain Plank module, so there is no new syntax yet.

```
let m = ai.model("claude-haiku-5-5", "Answer in one line.")   # Anthropic; key in ANTHROPIC_API_KEY
let q = ai.prompt("Summarize {topic}", ["topic": "plank"])    # fills {holes} in a template
print(m.ask(q))                                               # the text, or a throw with the server's words
```

`m.ask_json(question)` returns a `Json` value instead of text: it asks for only JSON, strips a code fence if the model adds one, and if the reply still does not parse it shows the model the error and tries once more before throwing.

Models: `ai.model(name, system = "")` is Anthropic, `ai.local(name, url, system = "")` is any OpenAI-compatible server (oMLX, Ollama, Turing), `ai.turing(system = "")` is Turing on this Mac (`localhost:8127`, answers questions through its own fixed pipeline and tools; it does not take a tool list, so use it with `ask`, not `ai.agent`), and `ai.mock()` needs no network: it answers `echo: <question>`, `json X` answers X (for `ask_json`), and `use NAME {json}` makes it call that tool, so tests stay byte-stable.

`tool fn` writes the tool for you. Put `tool` before a top-level `fn` whose parameters and result are `str`, `int`, `float` or `bool`, and the comment lines right above it become the model's description:

```
# Adds two whole numbers
tool fn add(a: int, b: int) -> int {
  return a + b
}
let bot = ai.agent(m, [add_tool()])
```

Besides `add`, the compiler defines `add_tool()`, which returns the `ai.Tool` with its schema read off the signature, so the schema cannot drift from the code. It needs `import "lib/ai.pk"` in the same file (with or without `as`), and a tool fn takes no defaults or type parameters. Without a comment the name is the description.

Tools and agents: `ai.tool(name, about, params, run)` is a function the model may call; `params` maps each argument name to `"str"`, `"int"`, `"float"` or `"bool"`, `run` takes the arguments as `Json` and returns text, and `t.schema()` is the JSON schema the model is shown. `ai.agent(m, [tools], memory = "", keep = 0)` returns an `Agent`; `a.run(task)` asks, runs the tools the model called, hands back the results, and repeats until the model answers in plain text, or throws after `max_steps` (10). A tool that throws, or a name the agent does not have, goes back to the model as an error result instead of stopping the run. `memory` is a file: the whole conversation is saved there after each run and loaded at the start of the next. `keep = 20` caps it at about the last 20 messages, cutting only where a turn starts so a tool result never loses the call that asked for it; 0 keeps everything. Tools and agents work with all three kinds of model: Anthropic, the mock, and a local OpenAI-compatible server (the conversation is converted to its `tool_calls` format and back). The tool's comment is the only thing that tells the model when to use it, so make it specific: "Adds two whole numbers" beats "math", and rewording it changes what the model does.
