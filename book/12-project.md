# 12. A project: where the money goes

<!-- index: spend, the project -->

You have met every part of the language. This chapter puts them together in one small tool, from an empty folder to a command you can keep using. It is called `spend`, and it answers one question: what did I spend it on?

Type it in as you go. There are three files and about 130 lines, and none of it is filler.

## Start from the end

Before writing any code, write down what using the tool should look like. Here is the finished thing:

```session
$ plank build spend.pk
spend
$ export SPEND_FILE=practice.txt
$ ./spend add 4.50 coffee
added $4.50 coffee
$ ./spend add 62.40 groceries
added $62.40 groceries
$ ./spend add 18.25 groceries
added $18.25 groceries
$ ./spend add 11 bus pass
added $11.00 bus pass
$ ./spend
groceries ############### $80.65
bus pass ## $11.00
coffee # $4.50
total $96.15
$ ./spend list
1. $4.50 coffee
2. $62.40 groceries
3. $18.25 groceries
4. $11.00 bus pass
```

That page of pretend typing settles most of the design. There are four commands: `add`, `undo`, `list`, and nothing at all for the totals, since that is the one you will want most. A thing can be more than one word. Amounts can leave off the cents. And it has to remember between runs, so there is a file.

## Money is not a float

<!-- index: money; float > why not for money -->

The first decision is how to hold an amount. A `float` looks right and is not:

```plank
fn main() {
  print(0.1 + 0.2 == 0.3)
  print(10 + 20 == 30)
}
```

```output
false
true
```

A float stores the nearest fraction it can, and the tiny misses add up. Count cents in an `int` instead and every sum is exact. The dot only exists at the edges, when reading what someone typed and when printing it back.

## The part that does not talk to anyone

Split the tool in two. One file knows about entries, amounts and the file on disk. The other knows about words typed at a prompt. The first one is easy to test because it never prints:

```plank log.pk
# A spending log: one entry to a line, the amount in cents, a tab, then what it was.
struct Entry {
  cents: int
  what: str
}

# "4.50" is 450 cents and "11" is 1100. Anything that is not an amount throws.
fn read_money(text: str) -> int {
  if not text.matches("^[0-9]+(\\.[0-9][0-9])?$") {
    throw "\(text) is not an amount, try 4.50"
  }
  let parts = text.split(".")
  let cents = if len(parts) == 2 { int(parts[1]) } else { 0 }
  return int(parts[0]) * 100 + cents
}

fn money(cents: int) -> str {
  let rest = cents % 100
  let padded = if rest < 10 { "0\(rest)" } else { str(rest) }
  return "$\(cents / 100).\(padded)"
}

fn read_line(line: str) -> Entry {
  let parts = line.split("\t")
  if len(parts) != 2 {
    throw "cannot read this line of the log: \(line)"
  }
  return Entry(int(parts[0]), parts[1])
}

# A log that does not exist yet is an empty one.
fn load(path: str) -> [Entry] {
  let lines = (read_file(path) ?? "").split("\n").filter(fn(line) => line != "")
  return lines.map(fn(line) => read_line(line))
}

fn save(path: str, entries: [Entry]) {
  let lines = entries.map(fn(e) => "\(e.cents)\t\(e.what)\n")
  if not write_file(path, lines.join("")) {
    throw "cannot write \(path)"
  }
}

fn totals(entries: [Entry]) -> [str: int] {
  let sums: [str: int] = [:]
  for e in entries {
    sums[e.what] = sums.get(e.what, 0) + e.cents
  }
  return sums
}
```

Three things to notice. `read_money` checks the whole shape of the text with a pattern before taking it apart, so `4.5`, `-3` and `lots` are all refused by the same line. `load` treats a missing file as an empty log, because the first time you run the tool there is no file and that is fine. But `read_line` throws on a line it does not understand. Skipping it would quietly lose money, and the next `save` would delete it for good.

The file format is as plain as it can be. You can open it in any editor, and other tools can read it.

## Test it before you use it

<!-- index: tests > before the rest is written -->

The rules are all in `log.pk`, so the test needs nothing else. Reading and printing amounts are opposites, which makes a good check: go there and back, and you should have what you started with:

```plank tests/log.pk
import "../log.pk" as log

fn main() {
  assert(log.read_money("4.50") == 450)
  assert(log.read_money("11") == 1100)
  for text in ["0.05", "4.50", "1200.00"] {
    assert(log.money(log.read_money(text)) == "$" + text, text)
  }
  for bad in ["4.5", "-3", "lots", ""] {
    assert(attempt(fn() => log.read_money(bad)).error() != nil, "took '\(bad)'")
  }

  let path = "/tmp/spend-test.txt"
  log.save(path, [log.Entry(450, "coffee"), log.Entry(1100, "bus pass"), log.Entry(325, "coffee")])
  let back = log.load(path)
  assert(len(back) == 3 and back[1].what == "bus pass", "round trip")
  assert(log.totals(back) == ["coffee": 775, "bus pass": 1100], "totals")
  remove_file(path)
  assert(log.load(path) == [], "no file is an empty log")
  print("ok")
}
```

```session
$ plank test
ok   tests/log.pk
1 of 1 passed
```

Amounts below a dollar are in there on purpose. `0.05` is where a careless `money` prints `$0.5`.

## The part that does

A command is one of a fixed set, and some carry values, so it is an enum. `parse` turns words into a `Command` or throws. `perform` carries one out. Keeping those apart means `perform` never sees a bad command, and the compiler tells you if you add a command and forget to handle it:

```plank spend.pk
# What did I spend it on? Run it as: spend add 4.50 coffee, spend undo, spend list, or just spend.
import "log.pk" as log

enum Command {
  add(cents: int, what: str)
  undo
  list
  total
}

fn parse(words: [str]) -> Command {
  if words == [] {
    return Command.total
  }
  match words[0] {
    "add" {
      if len(words) < 3 {
        throw "say how much and what for: add 4.50 coffee"
      }
      let what = words[2..].join(" ").split().join(" ")
      return Command.add(log.read_money(words[1]), what)
    }
    "undo" { return Command.undo }
    "list" { return Command.list }
    else { throw "unknown command \(words[0]); try add, undo or list" }
  }
}

fn bar(length: int) -> str {
  var marks = ""
  for _ in 0..length {
    marks += "#"
  }
  return marks
}

# Biggest first, each bar a share of everything spent.
fn chart(totals: [str: int]) {
  let sum = totals.values().sum()
  let names = totals.keys().sorted(by: fn(a, b) => totals[a] > totals[b])
  for name in names {
    let share = totals[name] * 18 / max(sum, 1)
    print(name, bar(max(share, 1)), log.money(totals[name]))
  }
  print("total", log.money(sum))
}

fn perform(command: Command, path: str) {
  let entries = log.load(path)
  match command {
    .add(cents, what) {
      entries.append(log.Entry(cents, what))
      log.save(path, entries)
      print("added", log.money(cents), what)
    }
    .undo {
      if entries == [] {
        throw "there is nothing to undo"
      }
      let last = entries.pop()
      log.save(path, entries)
      print("removed", log.money(last.cents), last.what)
    }
    .list {
      for i, e in entries {
        print("\(i + 1).", log.money(e.cents), e.what)
      }
    }
    .total { chart(log.totals(entries)) }
  }
}

fn main() {
  let path = env("SPEND_FILE") ?? (env("HOME") ?? ".") + "/.spend"
  try {
    perform(parse(args()), path)
  } catch err {
    print("spend:", err)
    exit(1)
  }
}
```

Read it from the bottom. `main` decides where the log lives, then does its work inside one `try`. Every `throw` in both files ends up there, so a mistake prints one line that starts with the tool's name, and the exit code tells the shell it failed. No other function has to think about errors at all.

`SPEND_FILE` is there so you can practise, and test, without touching your real log.

The line that makes `what` joins the words, splits them again and joins them once more. That turns any run of spaces or tabs into a single space. It matters because a tab inside a name would break the file format, and `"bus  pass"` should count as the same thing as `"bus pass"`.

## Try to break it

<!-- index: errors > finding them by trying -->

Now use it badly. This is the step that turns a program into a tool:

```session
$ plank build spend.pk
spend
$ export SPEND_FILE=practice.txt
$ ./spend
total $0.00
$ ./spend undo || echo "exit code $?"
spend: there is nothing to undo
exit code 1
$ ./spend add lots coffee
spend: lots is not an amount, try 4.50
$ ./spend add 4.50
spend: say how much and what for: add 4.50 coffee
$ ./spend fly
spend: unknown command fly; try add, undo or list
$ ./spend add 4.50 "bus	pass"
added $4.50 bus pass
$ ./spend undo
removed $4.50 bus pass
$ echo "half a line" > practice.txt
$ ./spend
spend: cannot read this line of the log: half a line
```

Each of those is a sentence you can act on. None of them is a crash, and none of them changed the log.

## Make it yours

`plank build` made `spend` a program of its own that does not need Plank to run. Copy it somewhere your shell looks, such as `/usr/local/bin`, and it works from any folder. Leave `SPEND_FILE` unset and it keeps its log in your home folder.

Run `plank fmt` once before you call it done, so the next change shows only what you changed.

## Summary

You started with a page of pretend typing, picked a representation that cannot drift, put the rules in a module that never prints, tested that module, and wrapped it in a thin layer that turns words into an enum and errors into sentences. Most small tools have this shape. Next you will open the compiler that built it.

> **Try it yourself**
>
> 1. Add `spend clear`, which asks `are you sure?` with `input` and empties the log on `yes`.
> 2. Put the date on each entry with `clock("%Y-%m-%d")`. Old logs have two parts to a line and new ones have three. Make `read_line` take both.
> 3. Add `spend since 2026-12-01`, using `parse_time` to compare the dates.
> 4. Line the bars up by padding every name to the length of the longest one.
