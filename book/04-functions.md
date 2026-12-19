# 4. Functions

<!-- index: functions; parameters; return -->

A function takes values in and may hand one back. Every parameter has a type, and so does the result:

```plank
fn area(w: float, h: float) -> float {
  return w * h
}

fn main() {
  print(area(3.0, 4.0))
}
```

```output
12
```

A function with a result type must return on every path. If one branch could fall off the end, Plank refuses to compile it and tells you which function. That rules out a whole family of bugs where a function quietly returns nothing.

Functions can be declared in any order. `main` can call a function written below it.

A function with no `->` does something rather than working something out. It ends when it reaches its closing brace, or earlier at a bare `return`:

```plank
fn countdown(from: int) {
  if from <= 0 {
    print("nothing to count")
    return
  }
  var n = from
  while n > 0 {
    print(n)
    n -= 1
  }
}

fn main() {
  countdown(3)
  countdown(0)
}
```

```output
3
2
1
nothing to count
```

Dealing with the odd case first and leaving is called an early return. The rest of the function can then assume the normal case, with no extra indent.

Why copy `from` into `n`? Because a parameter is a `let`. A function gets its own copy of each int, float and bool it is handed, and it cannot reassign them. The names you make inside a function belong to that one call and are gone when it returns, so two functions can both use `n` without treading on each other.

## Defaults and labels

<!-- index: parameters > defaults and labels -->

Parameters can have default values, and any call can name its arguments:

```plank
fn greet(name: str, greeting: str = "hello", times: int = 1) {
  for i in 0..times {
    print(greeting + ", " + name)
  }
}

fn main() {
  greet("ada")
  greet("grace", times: 2, greeting: "hi")
}
```

```output
hello, ada
hi, grace
hi, grace
```

Labels make a call read like a sentence and let you skip the defaults you are happy with. Once one argument has a label, the ones after it need labels too.

## More than one result

<!-- index: tuples -->

Return a tuple to hand back several values, and take it apart where you call:

```plank
fn divmod(a: int, b: int) -> (int, int) {
  return (a / b, a % b)
}

fn main() {
  let (q, r) = divmod(17, 5)
  print(q, r)
}
```

```output
3 2
```

## A worked example: days between two dates

<!-- index: dates -->

How many days are there from September 8 to December 18? The months have different lengths and some years have an extra day, so doing it in one go is fiddly. Cut it into questions small enough to answer in a few lines each.

Is it a leap year? Every fourth year is, except centuries, except every fourth century. How long is this month? Depends on the month, and for February on the year. What number is this day, counting from the start of 1970? Add up the whole years, then the whole months, then the day. With that last one, the answer is a subtraction:

```plank
fn is_leap(year: int) -> bool {
  return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
}

fn days_in(month: int, year: int) -> int {
  if month == 2 {
    return if is_leap(year) { 29 } else { 28 }
  }
  if month == 4 or month == 6 or month == 9 or month == 11 {
    return 30
  }
  return 31
}

# Days from January 1, 1970, which is day 0.
fn day_number(year: int, month: int, day: int) -> int {
  var total = day - 1
  for y in 1970..year {
    total += if is_leap(y) { 366 } else { 365 }
  }
  for m in 1..month {
    total += days_in(m, year)
  }
  return total
}

fn main() {
  print(day_number(2026, 12, 18) - day_number(2026, 9, 8))
  print(day_number(2024, 3, 1) - day_number(2024, 2, 1))
  print(day_number(1970, 1, 1))
}
```

```output
101
29
0
```

Look at what the pieces buy you. `main` reads like the question. Each function can be checked alone: the second line of output proves that 2024 was a leap year, and the third that day 0 is where we said. And `1..month` stops before `month`, the same rule as Figure 3-1, which is exactly right here because the current month is not over.

When a function gets hard to name, it is usually doing two jobs. Split it.

> **Note** In a real program, use `parse_time` from Appendix A, which does this for you. Days are a good exercise because the answer is easy to check on a calendar.

## Recursion

<!-- index: recursion; Fibonacci numbers -->

A function can call itself. This is the Fibonacci function, the one the landing page times:

```plank
fn fib(n: int) -> int {
  if n < 2 {
    return n
  }
  return fib(n - 1) + fib(n - 2)
}

fn main() {
  print(fib(20))
}
```

```output
6765
```

Every call that is not a base case makes two more. Figure 4-1 shows the whole tree for `fib(4)`.

![The nine calls behind fib(4). The filled ones are base cases; the dashed fib(2) is worked out twice.](art/recursion.svg)

Two things make recursion work. There must be a case that answers without calling itself, here `n < 2`, and every other call must move towards it. Leave out the first and the program calls itself until it runs out of memory for the calls.

Here is one that is not about maths. To reverse a string, reverse everything after the first character, then put that character at the end:

```plank
fn backwards(s: str) -> str {
  if len(s) < 2 {
    return s
  }
  return backwards(s[1..]) + s[0]
}

fn main() {
  print(backwards("plank"))
}
```

```output
knalp
```

To read a function like that, do not follow every call. Check that the short case is right, then trust the inner call to do its job and check the one line around it.

> **Note** Plank compiles to machine code, so `fib(35)` and its 30 million calls take a few hundredths of a second. Chapter 13 times it against four other languages.

## Summary

Every parameter and result has a type, and a function with a result must return on every path. Defaults and labels make calls read like sentences, tuples hand back more than one value, small functions turn a fiddly problem into easy ones, and recursion lets a function call itself. Next you will hold many values at once.

> **Try it yourself**
>
> 1. Write `max3(a, b, c)` that returns the biggest of three ints.
> 2. Give one of its parameters a default and call it both ways.
> 3. Write a recursive `sum_to(n)` and check it against `n * (n + 1) / 2`.
> 4. January 1, 1970 was a Thursday. Use `day_number` and `%` to write `weekday(year, month, day)`.
