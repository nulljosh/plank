# 6. Your own types

## Structs

<!-- index: structs; methods -->

A struct gives a name to a group of fields, and can carry the functions that work on them. Struct names start with a capital letter:

```plank
struct Account {
  owner: str
  balance: int = 0

  fn deposit(amount: int) {
    self.balance += amount
  }

  fn can_pay(amount: int) -> bool {
    return amount <= self.balance
  }
}

fn main() {
  let a = Account(owner: "ada")
  a.deposit(50)
  print(a.balance, a.can_pay(80))
  print(a)
}
```

```output
50 false
Account(owner: "ada", balance: 50)
```

Build one by calling its name, with fields in order or by label. Fields with a default can be left out. Inside a method, `self` is the struct the method was called on; you never list it as a parameter.

`print` shows a struct the way you would build it.

## Enums

<!-- index: enums -->

An enum is a value that is exactly one of a fixed set of cases. Cases can carry values of their own:

```plank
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

fn main() {
  let shapes = [Shape.circle(1.0), Shape.rect(w: 2.0, h: 3.0), Shape.dot]
  for s in shapes {
    print(s, s.area())
  }
}
```

```output
circle(r: 1) 3.14159
rect(w: 2, h: 3) 6
dot 0
```

Figure 6-1 shows the three shapes from this program in memory.

![An enum value is a tag and a row of slots. match looks at the tag and jumps straight to the right arm.](art/enum.svg)

## match

<!-- index: match -->

`match` picks the arm that fits the value and can pull out what a case carries. The part that matters most: Plank checks that you covered every case. Add a `triangle` to `Shape` and forget to handle it, and the program will not compile:

```
shapes.pk:7: match on Shape misses .triangle
```

`match` also works on numbers and strings, with `else` for the rest, and it can produce a value:

```plank
fn main() {
  for code in [200, 404, 500] {
    let word = match code {
      200 { "ok" }
      404 { "not found" }
      else { "trouble" }
    }
    print(code, word)
  }
}
```

```output
200 ok
404 not found
500 trouble
```

## Types with parameters

<!-- index: generic types -->

A struct or function can work for any type, written as a parameter in angle brackets:

```plank
struct Stack<T> {
  items: [T] = []

  fn push(x: T) {
    self.items.append(x)
  }

  fn top() -> T? {
    return self.items.last()
  }
}

fn main() {
  let s = Stack<str>()
  s.push("a")
  s.push("b")
  print(s.top() ?? "empty", len(s.items))
}
```

```output
b 2
```

Plank compiles a separate version for each type you use, so a `Stack<str>` runs as fast as one written by hand for strings.

## Traits

<!-- index: traits -->

Two types often do the same job in different ways. A trait names the job, and each type says how it does it with an `impl`:

```plank
trait Priced {
  fn cents() -> int

  fn price() -> str {
    return "$\(self.cents() / 100).\(self.cents() % 100)"
  }
}

struct Board {
  feet: int
}

struct Nails {
  count: int
}

impl Priced for Board {
  fn cents() -> int {
    return self.feet * 275
  }
}

impl Priced for Nails {
  fn cents() -> int {
    return self.count * 4
  }

  fn price() -> str {
    return "\(self.cents()) cents"
  }
}

fn total<T: Priced>(things: [T]) -> int {
  var sum = 0
  for t in things {
    sum += t.cents()
  }
  return sum
}

fn main() {
  print(Board(6).price(), Nails(30).price())
  print(total([Board(6), Board(8)]), total([Nails(30)]))
}
```

```output
$16.50 120 cents
3850 120
```

`cents` has no body in the trait, so every impl must write it. `price` has one, so `Board` gets it for free and `Nails` writes its own. `<T: Priced>` lets `total` take a list of any type with an impl of `Priced`, and nothing else: hand it a list of ints and the error names the trait that is missing.

> **Note** A trait is not a type. A list holds boards or nails, not both; when you need both in one list, that is what an enum is for.

## One owner

<!-- index: own struct; owners; drop -->

Most of the time you do not think about when a value goes away. For some things it matters: a tap you opened has to be closed, once, by somebody. An `own struct` always has exactly one owner, and it is gone when its owner is done:

```plank
own struct Tap {
  name: str
  litres: int = 0

  fn drop() {
    print("closed \(self.name) after \(self.litres) litres")
  }

  fn run(n: int) {
    self.litres += n
  }
}

fn fill(t: Tap, buckets: int) {
  t.run(buckets * 10)
}

fn give_away(t: own Tap) {
  print("thanks for \(t.name)")
}

fn main() {
  let kitchen = Tap("kitchen")
  let garden = Tap("garden")
  fill(kitchen, 2)
  give_away(garden)
  print("done")
}
```

```output
thanks for garden
closed garden after 0 litres
done
closed kitchen after 20 litres
```

`fill` borrows the tap: it can use it, but when it returns, the tap is still yours. `give_away` says `own`, so it keeps the tap, and the tap is closed when `give_away` ends. If you use `garden` after that, the program does not compile, and the error names the line where you gave it away. `kitchen` is closed at the last brace. It would be closed after a `throw` too.

> **Note** Use a plain `struct` until something has to be closed or freed at a known moment. A plain one can go in lists and be shared, and an own one cannot.

> **Try it yourself**
>
> 1. Add a `withdraw` method to `Account` that refuses to go below zero.
> 2. Add a `triangle` case to `Shape` and watch `match` refuse to compile until you handle it.
> 3. Give `Stack` a `pop` method, push three numbers and pop them all.
> 4. Write `impl Priced for int`, where the int is already a number of cents, and pass `total` a list of ints.
