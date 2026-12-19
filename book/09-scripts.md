# 9. Talking to the world

Plank is meant for real scripts, so files, folders, the shell, JSON and HTTP are built in.

## Files

<!-- index: files; reading files => files -->

```plank
fn main() {
  write_file("notes.txt", "milk\neggs\n")
  append_file("notes.txt", "bread\n")
  let text = read_file("notes.txt") ?? ""
  for line in text.trim().split("\n") {
    print("-", line)
  }
  print(exists("notes.txt"), remove_file("notes.txt"), exists("notes.txt"))
}
```

```output
- milk
- eggs
- bread
true true false
```

`read_file` gives a `str?`: `nil` when the file cannot be read, so you decide what that means. `?? ""` treats a missing file as an empty one, which is right for notes and wrong for a config file you cannot run without.

`write_file` replaces the whole file and `append_file` adds to the end. Both make the file if it is not there, and both give back `true` when it worked.

## Folders

<!-- index: folders -->

`list_dir` gives the names inside a folder, sorted. They are names, not paths, so join them to the folder before you open one:

```plank
fn main() {
  mkdir("inbox")
  write_file("inbox/b.txt", "second")
  write_file("inbox/a.txt", "first")
  for name in list_dir("inbox") {
    let path = "inbox/" + name
    print(name, len(read_file(path) ?? ""), is_dir(path))
  }
  print(list_dir("nowhere"))
}
```

```output
a.txt 5 false
b.txt 6 false
[]
```

`cwd()` is the folder the program was started in, and every path that does not begin with `/` is counted from there.

## Arguments and input

<!-- index: arguments, command line; input -->

`args()` is the list of words after the program's name. `read_stdin()` takes everything piped in, so a Plank program fits in a shell pipeline:

```plank greet.pk
fn main() {
  let names = if args() == [] { read_stdin().split() } else { args() }
  if names == [] {
    print("usage: greet name ...")
    exit(1)
  }
  for name in names {
    print("hello,", name)
  }
}
```

```session
$ plank run greet.pk ada grace
hello, ada
hello, grace
$ echo "linus" | plank run greet.pk
hello, linus
$ plank run greet.pk || echo "it failed"
usage: greet name ...
it failed
```

`exit(1)` is how a program tells the shell that something went wrong. Zero means fine, and that is what you get by reaching the end of `main`. `input("name? ")` asks for a single line, and `env("HOME")` reads an environment variable as a `str?`.

## The shell

<!-- index: shell, running commands in -->

`run` runs a command and gives back what it printed. `status()` is its exit code. `quote` makes any text safe to pass as one argument:

```plank
fn main() {
  let name = "two words"
  let out = run("echo " + quote(name)).trim()
  print(out, status())
}
```

```output
two words 0
```

Read `status()` right after the `run` it belongs to, because the next one replaces it. And never build a command out of somebody else's text without `quote`. A file named `; rm -rf ~` is a legal file name.

## JSON

<!-- index: JSON -->

`json_parse` reads JSON into a `Json` value. The helpers pull typed values out of it, and `.text()` writes it back:

```plank
fn main() {
  let doc = json_parse("{\"name\": \"plank\", \"tags\": [\"small\", \"fast\"], \"stars\": 42}")
  print(doc.get("name").str(), doc.get("stars").int())
  for t in doc.get("tags").items() {
    print("tag:", t.str())
  }
  print(Json.object(["ok": Json.bool(true)]).text())
}
```

```output
plank 42
tag: small
tag: fast
{"ok":true}
```

## HTTP

<!-- index: HTTP; web, the => HTTP -->

`http("GET", url)` sends a request and gives back the body; `status()` has the HTTP code afterwards. With a body and a list of headers it posts:

```
let reply = http("POST", "https://example.com/api", "{\"q\": 1}", ["content-type: application/json"])
if status() != 200 {
  print("failed:", status())
}
```

`status()` is 200 when all went well. If the request never got through at all, it holds curl's exit code instead, which is always under 100.

## A worked example: what is failing?

A web server writes one line for every request: the address asked for, the status code it sent back, and how long it took in milliseconds. You want to know which addresses fail, how often, and how slow the site is.

The plan is the one behind almost every script of this kind. Read the lines, turn each into something with a shape, add it up, write the result. Lines that make no sense get counted, not ignored in silence:

```plank
struct Hit {
  path: str
  code: int
  ms: int
}

fn parse(line: str) -> Hit {
  let parts = line.split()
  if len(parts) != 3 {
    throw "expected path, code, time"
  }
  return Hit(parts[0], int(parts[1]), int(parts[2]))
}

fn main() {
  write_file("access.log", "/ 200 12\n/book 200 31\n/api 500 240\noops\n/api 500 198\n/old 404 3\n")
  var hits: [Hit] = []
  var skipped = 0
  for line in (read_file("access.log") ?? "").trim().split("\n") {
    try {
      hits.append(parse(line))
    } catch err {
      skipped += 1
    }
  }

  let failed: [str: int] = [:]
  for h in hits.filter(fn(h) => h.code >= 400) {
    failed[h.path] = failed.get(h.path, 0) + 1
  }
  let worst = failed.keys().sorted(by: fn(a, b) => failed[a] > failed[b])
  for path in worst {
    print(path, "failed", failed[path], if failed[path] == 1 { "time" } else { "times" })
  }

  let mean = hits.map(fn(h) => h.ms).sum() / len(hits)
  print(len(hits), "requests,", mean, "ms on average,", skipped, "line skipped")

  let report = Json.object(["requests": Json.number(float(len(hits))), "worst": Json.string(worst[0])])
  write_file("report.json", report.text())
  print(read_file("report.json") ?? "no report")
}
```

```output
/api failed 2 times
/old failed 1 time
5 requests, 96 ms on average, 1 line skipped
{"requests":5,"worst":"/api"}
```

`parse` is strict and throws. The loop around it decides that a bad line is not worth stopping for. Keeping those apart means you can use `parse` somewhere stricter later. The JSON at the end is for the next program: people read the printed lines, and another script can read `report.json`.

To run it on a real log, replace the `write_file` line with a path from `args()`. Together these tools cover most of what people reach for Python to do: read some files, call a command, hit an API, write a report.

## Summary

Files, folders, arguments, standard input, the shell, JSON and HTTP are all built in, which covers most everyday scripting. Missing files come back as `nil`, so you decide what that means. Next you will split a program across files.

> **Try it yourself**
>
> 1. Write a script that counts the lines in a file named on the command line.
> 2. Run `ls` from Plank and print how many entries it found.
> 3. Read a JSON file and print one field from it.
> 4. Make the log program print the slowest request and its address.
