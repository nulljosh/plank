"""Compile every example, diff its output. `python3 test.py` tests plank.py and compares the compiler written in Plank
with it; `python3 test.py path/to/plank` puts another plank, the one people install, through everything but that."""
import glob, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

PLANK = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "./plank"

fails = 0
# every example and app, diffed against its .out; every tests/*.pk must print ok.
# Then all of it again with the collector running every 4KB, so a missed root shows up here and not in a user's program.
programs = sorted(glob.glob("examples/*.pk")) + sorted(glob.glob("apps/*.pk")) + sorted(glob.glob("tests/*.pk"))
rounds = [[(src, env_name, env) for src in programs] for env_name, env in (("", {}), (" [gc every 4KB]", {"PLANK_GC": "4000"}))]

def run_one(job):
    src, env_name, env = job
    want = open(src[:-3] + ".out").read() if not src.startswith("tests/") else "ok\n"
    got = subprocess.run([PLANK, "run", src], capture_output=True, text=True, env={**os.environ, **env})
    ok = got.returncode == 0 and got.stdout == want
    return ok, ("ok   " if ok else "FAIL ") + src + env_name + ("" if ok else "\n" + got.stdout + got.stderr)

# every program compiles and links on its own, so they run side by side; the output keeps the list's order. One round
# ends before the next starts: some programs keep a scratch file in /tmp, and two copies at once would share it
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
    for jobs in rounds:
        for ok, line in pool.map(run_one, jobs):
            fails += not ok
            print(line)

# bad programs fail with a line number, not a traceback, at compile time and at run time
BAD = [
    # compile time
    ("fn main() {\n  x = 1\n}\n", ":2: unknown variable 'x'"),
    ("fn main() {\n  print(1 + \"a\")\n}\n", ":2: int + str: types must match, use str()"),
    ("fn main() {\n  let x = 1\n  x = 2\n}\n", ":3: 'x' is a let, use var to reassign it"),
    ("fn f() -> int {\n  print(1)\n}\nfn main() {\n}\n", ":1: function 'f' can reach its end without returning"),
    ("fn main() {\n  print(\"abc)\n}\n", ":2: this string never ends"),
    ("fn main() {\n  let xs = []\n}\n", ":2: an empty list needs its type"),
    ("fn main() {\n  let xs = [1, \"a\"]\n}\n", ":2: a list holds one type"),
    ("struct P {\n  x: int\n}\nfn main() {\n  print(P().x)\n}\n", ":5: P is missing 'x'"),
    ("struct P {\n  x: int\n}\nfn main() {\n  print(P(1).y)\n}\n", ":5: P has no field 'y', it has x"),
    ("enum S {\n  a\n  b\n}\nfn main() {\n  match S.a {\n    .a { }\n  }\n}\n", ":6: match on S misses .b"),
    ("fn main() {\n  let x: int? = 1\n  print(x + 1)\n}\n", ":3: int? + int: types must match, use if let, ??"),
    ("fn main() {\n  let f = fn(x) => x\n}\n", ":2: say what type x is"),
    ("fn main() {\n  let f = fn(x: int) => x\n  print(f(\"a\"))\n}\n", ":3: f wants int, got str"),
    ("fn main() {\n  print(len(5))\n}\n", ":2: len() needs a str, a list or a dict, got int"),
    ("fn main() {\n  break\n}\n", ":2: break outside a loop"),
    ("fn main() {\n  print(1\n}\n", ":3: missing ) for the ( opened on line 2"),
    ("fn main() {\n  let s = \"abc\"\n  s[0] = \"x\"\n}\n", ":3: strings cannot be changed in place"),
    ("import \"nowhere.pk\"\nfn main() {\n}\n", ":1: cannot import 'nowhere.pk'"),
    ("fn main() {\n  throw \"nope\"\n}\n", ":2: nope"),
    ("fn main() {\n  throw 5\n}\n", ":2: throw takes a str message, got int"),
    ("fn main() {\n  assert(1)\n}\n", ":2: assert(cond) or assert(cond, message)"),
    ("fn main() {\n  let x: int? = 1\n  print(x == \"a\")\n}\n", ":3: int? == str: these can never be equal"),
    ("fn main() {\n  http(\"GET\")\n}\n", ":2: http(method, url, body?, headers?)"),
    ("fn f<T>(a: T, b: T) -> T {\n  return a\n}\nfn main() {\n  f(1, \"a\")\n}\n", ":5: f() got T as int and then as str"),
    ("struct S<T> {\n  x: T\n}\nfn main() {\n  let s = S<int, str>(1)\n}\n", ":5: S takes 1 type parameter, got 2"),
    ("struct S<T> {\n  xs: [T] = []\n}\nfn main() {\n  let s = S()\n}\n", ":5: cannot tell what T is from the arguments to S; say it: S<int>(...)"),
    ("struct P {\n  x: int\n}\nfn main() {\n  let p: P<int> = P(1)\n}\n", ":5: P is not generic, it takes no <>"),
    ("fn f<T>() -> T {\n  throw \"x\"\n}\nfn main() {\n  f()\n}\n", ":5: cannot tell what T is from the arguments to f()"),
    ("fn main() {\n  let x = if true { 1 } else { \"a\" }\n}\n", ":2: the two sides of this if are int and str"),
    ("fn main() {\n  let x = if true { 1 }\n}\n", ":2: an if used as a value needs an else"),
    ("fn main() {\n  while let x = 5 {\n  }\n}\n", ":2: while let unwraps an optional each time round, int is never nil"),
    ("fn main() {\n  for i, x in 0..3 {\n  }\n}\n", ":2: a range gives one number at a time"),
    ("fn main() {\n  print([\"a\"].sum())\n}\n", ":2: sum() needs a list of int or float, got [str]"),
    ("fn main() {\n  let f = fn(x: int) {\n    if x > 0 { return 1 }\n    return \"s\"\n  }\n}\n", ":4: returning str from a function that returns int"),
    ("fn main() {\n  let t = (1, 2)\n  print(t.5)\n}\n", ":3: this tuple has 2 parts, .0 to .1; there is no .5"),
    ("fn main() {\n  let (a, b) = 5\n}\n", ":2: let (a, b) needs a tuple on the right, got int"),
    ("fn main() {\n  let (a, b) = (1, 2, 3)\n}\n", ":2: this tuple has 3 parts, the let names 2"),
    ("extern fn f(xs: [int]) -> int\nfn main() {\n}\n", ":1: extern fn f can only pass numbers, bool and str, not [int]"),
    ("struct P {\n  x: int\n}\nfn main() {\n  print(P(1)?.x)\n}\n", ":5: ?. is for an optional, and P is never nil"),
    ("extern fn nope_not_real(x: int) -> int\nfn main() {\n  print(nope_not_real(1))\n}\n", ":0: the C library has no function called nope_not_real"),
    (f"import \"{os.path.abspath('examples/lib/money.pk')}\" as money\nfn main() {{\n  print(money.nope())\n}}\n", ":3: module money has nothing called nope"),
    ("fn main() {\n  print(clock(1, 2))\n}\n", ":2: clock() takes a format string and maybe a time as a float"),
    ("fn main() {\n  let x = 5?\n}\n", ":2: ? takes the value out of a Result, and int is not one"),
    ("fn f() -> int {\n  return Result.ok(1)?\n}\nfn main() {\n}\n", ":2: ? needs the function to return a Result"),
    ("import \"github.com/nulljosh\"\nfn main() {\n}\n", ':1: a package import looks like "github.com/user/repo@tag/path/file.pk"'),
    ("tool fn f(a: int) -> int {\n  return a\n}\nfn main() {\n}\n", ':1: tool fn needs import "lib/ai.pk"'),
    (f"import \"{os.path.abspath('lib/ai.pk')}\" as ai\ntool fn f(a: [int]) -> int {{\n  return 1\n}}\nfn main() {{\n}}\n", ":2: tool fn parameter a is [int]; the model can pass str, int, float or bool"),
    ("fn main() {\n\n  print(\"a \\(str(\"b \\(nope)\"))\")\n}\n", ":3: unknown variable 'nope'"),
    ("fn f(x: int) -> int\n  requires { x }\n{\n  return x\n}\nfn main() {\n}\n", ":2: condition must be bool, got int"),
    ("fn f(x: int)\n  ensures { result > 0 }\n{\n}\nfn main() {\n}\n", ":2: unknown variable 'result'"),
    # run time
    ("fn f(x: int, s: str) -> int\n  requires { x > 0 }\n{\n  return x\n}\nfn main() {\n  f(0, \"a\")\n}\n", ":2: f() requires this, got x = 0, s = a"),
    ("fn f(x: int) -> int\n  requires { x > 0 }\n  ensures { result > x }\n{\n  return x\n}\nfn main() {\n  f(4)\n}\n", ":3: f() ensures this, gave 4 for x = 4"),
    ("fn main() {\n  print(\"x\".matches(\"[\"))\n}\n", ":2: bad pattern"),
    ("fn main() {\n  let xs = [1]\n  xs.insert(5, 2)\n}\n", ":3: index 5 is out of range for a list of 1"),
    ("fn main() {\n  json_parse(\"[1,\")\n}\n", ":2: bad JSON: the text ends in the middle of a value"),
    ("fn main() {\n  json_parse(\"{}\").get(\"x\")\n}\n", "no key \"x\" in this JSON object"),
    ("fn main() {\n  assert(1 > 2, \"math broke\")\n}\n", ":2: assertion failed: math broke"),
    ("fn main() {\n  print(\"abc\"[5])\n}\n", ":2: index 5 is out of range for a string of 3"),
    ("fn main() {\n  let xs = [1, 2]\n  print(xs[2])\n}\n", ":3: index 2 is out of range for a list of 2"),
    ("fn main() {\n  let xs: [int] = []\n  print(xs.pop())\n}\n", ":3: pop() on an empty list"),
    ("fn main() {\n  print(int(\"4x\"))\n}\n", ":2: int() got text that is not a whole number"),
    ("fn main() {\n  let d = [\"a\": 1]\n  print(d[\"b\"])\n}\n", ':3: key "b" is not in this dict'),
    ("fn main() {\n  let x: int? = nil\n  print(x!)\n}\n", ":3: unwrapped nil with !"),
]
for src, want in BAD:
    bad = subprocess.run([PLANK, "run", "/dev/stdin"], input=src, capture_output=True, text=True)
    ok = bad.returncode == 1 and want in bad.stderr
    fails += not ok
    print(("ok   " if ok else "FAIL ") + "error" + want)
    if not ok:
        print(bad.stdout + bad.stderr)
if fails:
    sys.exit(1)

# plank check finds the two functions in tests/contracts.pk that are wrong on purpose, and passes the rest;
# it never calls a function that could write a file, and it survives a crash, a hang and a requires nothing can meet
import tempfile
want = {"divide": "ok", "largest": "FAIL", "biggest": "skip", "push": "FAIL", "half": "ok", "quarter": "ok", "count": "ok", "Account.take": "skip"}
def verdicts(path):
    out = subprocess.run([PLANK, "check", path], capture_output=True, text=True)
    return out.returncode, {m[2]: m[1] for m in re.finditer(r"^(ok|FAIL|skip) +([\w.]+)", out.stdout, re.M)}, out.stdout + out.stderr
odd = os.path.join(tempfile.mkdtemp(), "odd.pk")
open(odd, "w").write("""fn helper(p: str) {
  write_file(p, "x")
}
fn danger(p: str) requires { p != "" } { helper(p) }
fn never(a: int) requires { a > 5 and a < 5 } { print(a) }
fn mean(xs: [int]) -> int ensures { result <= xs.max()! } { return xs.sum() / len(xs) }
fn big(a: int, q: float?, d: [str: int]) -> int requires { a > 900 } ensures { result == a } {
  print("plank: noise")
  return a
}
""")
for path, hope in ((("tests/contracts.pk"), want), (odd, {"danger": "skip", "never": "skip", "mean": "FAIL", "big": "ok"})):
    code, got, said = verdicts(path)
    ok = code == 1 and got == hope
    print(("ok   " if ok else "FAIL ") + "plank check " + os.path.basename(path))
    if not ok:
        print(said)
        sys.exit(1)

# the same file gets the same answer every time
ok = verdicts("tests/contracts.pk") == verdicts("tests/contracts.pk")
print(("ok   " if ok else "FAIL ") + "plank check says the same thing twice")
if not ok:
    sys.exit(1)

# a static build runs; on Linux it carries libc, on macOS it is a normal binary with a note
import tempfile
exe = os.path.join(tempfile.mkdtemp(), "hello")
built = subprocess.run([PLANK, "build", "examples/hello.pk", "--static", "-o", exe], capture_output=True, text=True)
ran = subprocess.run([exe], capture_output=True, text=True) if built.returncode == 0 else None
ok = ran is not None and ran.stdout == open("examples/hello.out").read()
if sys.platform != "darwin" and ok:
    ok = b"statically linked" in subprocess.run(["file", exe], capture_output=True).stdout or b"static-pie" in subprocess.run(["file", exe], capture_output=True).stdout
print(("ok   " if ok else "FAIL ") + "plank build --static")
if not ok:
    print(built.stdout + built.stderr + (ran.stdout + ran.stderr if ran else ""))
    sys.exit(1)

# the repl: only new output shows, a bad line is dropped, a bare expression prints itself
script = "let xs = [3, 1]\nxs.sorted()\nfn twice(n: int) -> int {\n  return n * 2\n}\ntwice(21)\nnope\nxs.append(9)\nlen(xs)\n"
got = subprocess.run([PLANK, "repl"], input=script, capture_output=True, text=True).stdout
want = "[1, 3]\n42\nerror: unknown variable 'nope'\n3\n"
ok = want in got.replace("> ", "").replace(". ", "")  # prompts are printed inline, strip them
print(("ok   " if ok else "FAIL ") + "plank repl")
if not ok:
    print(got)
    sys.exit(1)

# every .pk in the repo is laid out the way plank fmt would lay it out
fmt = subprocess.run([PLANK, "fmt", "--check"], capture_output=True, text=True)
print(("ok   " if fmt.returncode == 0 else "FAIL ") + "plank fmt --check")
if fmt.returncode:
    print(fmt.stdout + fmt.stderr)
    sys.exit(1)

# plank doc knows every built-in the compiler has, and nothing it does not
import importlib.util
spec_mod = importlib.util.spec_from_file_location("plankmod", "plank.py")
builtins = set(re.findall(r"def b_(\w+)\(", open("plank.py").read())) | {"sqrt", "floor", "ceil", "round"} | {"spawn", "parallel", "cores", "Channel"}  # these and the rest are in compiler/ only
sizes = {s + b for s in "ui" for b in ("8", "16", "32")}
builtins |= sizes | {how + s for how in ("peek_", "poke_") for s in sizes} | {"bit_and", "bit_or", "bit_xor", "bit_not", "shift_left", "shift_right"} | {"warn", "char", "code"}
docs_names = set(re.findall(r'^    "(\w+)": \(', open("plank.py").read(), re.M))
undoc = sorted(builtins - docs_names)
extra = sorted(docs_names - builtins)
print(("ok   " if not undoc and not extra else "FAIL ") + "plank doc covers the built-ins")
if undoc or extra:
    print("missing:", undoc, "extra:", extra)
    sys.exit(1)
shown = subprocess.run([PLANK, "doc", "sleep"], capture_output=True, text=True).stdout
if "Waits that long" not in shown:
    print("FAIL plank doc sleep"); sys.exit(1)

# every built-in, keyword and method the compiler knows is in docs/SPEC.md, and every CLI command in README.md
src = open("plank.py").read()
spec = open("docs/SPEC.md").read()
names = sorted(set(re.findall(r"def b_(\w+)\(", src)) | set(re.findall(r'"(\w+)": \("pk_\w+"', src)))
names += sorted(set(re.findall(r'KEYWORDS = \{([^}]*)\}', src)[0].replace('"', "").replace("\n", "").replace(" ", "").split(",")))
names += ["append", "pop", "map", "filter", "reduce", "sort", "sorted", "first", "last", "index_of", "insert", "remove_at",
          "reverse", "reversed", "sum", "min", "max", "enumerate", "join", "keys", "values", "get", "remove", "items"]
undocumented = [n for n in names if n and not re.search(r"\b" + re.escape(n) + r"\b", spec)]
readme = open("README.md").read()
undocumented += ["plank " + c for c in ("run", "build", "emit", "test", "repl", "fmt", "check", "prove", "lsp", "lock", "write") if "plank " + c not in readme]
print(("ok   " if not undocumented else "FAIL ") + f"docs cover the language ({len(names)} names)")
if undocumented:
    print("not in the docs:", ", ".join(undocumented))
    sys.exit(1)

# the score typed on the landing page must match the scorecard
import re
score = re.search(r"(\d+) of (\d+)\.", open("docs/COMPARE.md").read()).groups()
ok = f"{score[0]} of {score[1]} everyday things" in open("site/index.html").read()
print(("ok   " if ok else "FAIL ") + f"landing shows the {score[0]}/{score[1]} scorecard")
if not ok:
    sys.exit(1)

# phone layout: sections keep their 20px side padding (text once sat flush left on iPhone) and the grids fall to one clip-proof column
css = open("site/landing.css").read()
phone = "\n".join(re.findall(r"@media \(max-width: 640px\) \{.*?(?=\n@media|\n/\*|\Z)", css, re.S))
ok = bool(re.search(r"\.sec \{[^}]*padding: 72px 20px", css)) and ".sec { padding: " not in phone
ok = ok and all(f"{g} {{ grid-template-columns: minmax(0, 1fr); }}" in phone for g in (".wall", ".panes", ".grid"))
print(("ok   " if ok else "FAIL ") + "landing keeps side padding and clip-proof grid on phones")
if not ok:
    sys.exit(1)

# plank lsp, asked what an editor asks; only the native plank has it
# The second time the collector runs all the while: a server lives long, and that is how a value freed too early shows
def editor(plank):
    for name, env in (("", {}), (" [gc every 4KB]", {"PLANK_GC": "4000"})):
        out = subprocess.run([sys.executable, "tests/lsp.py", plank], capture_output=True, text=True, env={**os.environ, **env})
        print(("FAIL " if out.returncode else "ok   ") + "plank lsp answers an editor" + name)
        if out.returncode:
            print(out.stderr)
            sys.exit(1)

# what only the native plank can do: tests/native, three times with the collector running all the time, since tasks
# do not run in the same order twice. Then the errors
LATE = [
    ("let a = b\nlet b = a\n\nfn main() {\n  print(1)\n}\n", ":1: 'a' is made from itself"),
    ("let a = [1]\n\nfn main() {\n  print(1)\n}\n", ":1: a let at the top of a file is a number, a bool or a str"),
    ("var a = 1\n\nfn main() {\n  print(1)\n}\n", ":1: a var at the top of a file could change under anybody"),
    ("let a = 1\nlet a = 2\n\nfn main() {\n  print(1)\n}\n", ":2: 'a' is defined twice"),
    ("let a: int = \"x\"\n\nfn main() {\n  print(1)\n}\n", ":1: 'a' is declared int but assigned str"),
    ("let a = 1\n\nfn main() {\n  a = 2\n}\n", ":4: 'a' is a let at the top of the file, and stays what it is"),
    ("fn main() {\n  print([1] + [\"a\"])\n}\n", ":2: [int] + [str]: types must match"),
    ("own struct F {\n  n: int\n}\n\nfn eat(f: own F) {\n}\n\nfn two(a: F, b: F) {\n}\n\nfn main() {\n  let a = F(1)\n  eat(a)\n  print(a.n)\n}\n", ":14: 'a' was given away on line 13"),
    ("own struct F {\n  n: int\n}\n\nfn eat(f: own F) {\n}\n\nfn two(a: F, b: F) {\n}\n\nfn main() {\n  let a = F(1)\n  for i in 0..2 {\n    eat(a)\n  }\n}\n", ":14: 'a' is given away here, and the next time round the loop it would be gone"),
    ("own struct F {\n  n: int\n}\n\nfn eat(f: own F) {\n}\n\nfn two(a: F, b: F) {\n}\n\nfn main() {\n  let a = F(1)\n  if a.n > 1 {\n    eat(a)\n  }\n  print(a.n)\n}\n", ":16: 'a' was given away on line 14"),
    ("own struct F {\n  n: int\n}\n\nfn eat(f: own F) {\n}\n\nfn two(a: F, b: F) {\n}\n\nfn main() {\n  let a = F(1)\n  two(a, a)\n}\n", ":13: this call gets 'a' twice, and could change one under the other"),
    ("own struct F {\n  n: int\n}\n\nfn eat(f: own F) {\n}\n\nfn two(a: F, b: F) {\n}\n\nfn main() {\n  let a = F(1)\n  let xs = [a]\n}\n", ":13: F has one owner, and a [F] is not one"),
    ("own struct F {\n  n: int\n}\n\nfn eat(f: own F) {\n}\n\nfn two(a: F, b: F) {\n}\n\nfn main() {\n  let a = F(1)\n  let f = fn() => a.n\n}\n", ":13: 'a' has one owner, so a closure cannot hold on to it"),
    ("own struct F {\n  n: int\n}\n\nfn next(f: own F) -> F {\n  return F(f.n + 1)\n}\n\nfn main() {\n  let a = F(1)\n  print(a == next(a))\n}\n", ":11: 'a' is given away while the same line is still using it"),
    ("own struct F {\n  n: int\n}\n\nfn eat(f: own F) -> int {\n  return f.n\n}\n\nfn both<T>(f: F, x: T) {\n}\n\nfn main() {\n  let a = F(1)\n  both(a, eat(a))\n}\n", ":14: 'a' is given away while the same line is still using it"),
    ("own struct F {\n  n: int\n}\n\nfn f(a: F) -> F {\n  return a\n}\n\nfn main() {\n}\n", ":6: 'a' is only borrowed here, so it cannot be given away; to keep it, the parameter has to say a: own F"),
    ("own struct F {\n  n: int\n}\n\nstruct S {\n  f: F\n}\n\nfn main() {\n}\n", ":5: F has one owner, so a struct that holds one has to be an own struct too: own struct S"),
    ("fn main() {\n  let x: u8 = 256\n}\n", ":2: 256 does not fit in a u8, which holds 0 to 255"),
    ("fn main() {\n  let xs: [i8] = [1, -129]\n}\n", ":2: -129 does not fit in a i8, which holds -128 to 127"),
    ("fn main() {\n  print(u8(1) + u16(1))\n}\n", ":2: u8 + u16: types must match, use u8() or int()"),
    ("fn main() {\n  let n = 5\n  let x: u8 = n\n}\n", ":3: 'x' is declared u8 but assigned int"),
    ("fn main() {\n  print(bit_and(1.5, 2.0))\n}\n", ":2: bit_and() needs two ints of one type, got float, float"),
    ("fn main() {\n  print(peek_u8(64))\n}\n", ":2: peek_u8() reads raw memory, and nothing checks the address, so it has to be inside unsafe { }"),
    ("fn look(at: int) -> u8\n  uses { }\n{\n  unsafe {\n    return peek_u8(at)\n  }\n}\n\nfn main() {\n  print(look(64))\n}\n", ":2: look() says it uses nothing, but it can reach peek_u8(); that is memory"),
    ("fn main() {\n  var n = 0\n  spawn(fn() {\n    n += 1\n  })\n}\n", ":4: a task has its own copy of n, so this change would be lost"),
    ("fn main() {\n  let xs: [int] = []\n  spawn(fn() => xs.append(1))\n}\n", ":3: a task has its own copy of xs"),
    ("fn main() {\n  spawn(fn(x: int) => x)\n}\n", ":2: spawn() takes one function that takes nothing"),
    ("fn main() {\n  let c = Channel<int>()\n  c.send(\"a\")\n}\n", ":3: this Channel takes int, got str"),
    ("fn main() {\n  let c = Channel<int?>()\n}\n", ":2: Channel takes one type, and not one that can be nil"),
    ("fn main() {\n  let d: [fn() -> int: int] = [:]\n}\n", ":2: a dict key has to be a value that can be compared"),
    ("fn main() {\n  let d = [(1, 2): 3]\n  print(d[(1, \"a\")])\n}\n", ":3: this dict's keys are (int, int), got (int, str)"),
    ("fn main() {\n  let d = [(1, 2): 3]\n  print(d[(2, 1)])\n}\n", ":3: key (2, 1) is not in this dict"),
    ("fn main() {\n  for x in Channel<int>() {\n    print(x)\n  }\n}\n", ":2: nothing left to receive"),
    ("fn main() {\n  spawn(fn() {\n    print([1][5])\n  })\n  print(\"first\")\n}\n", "first\n/dev/stdin:3: index 5 is out of range for a list of 1"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nimpl Shape for Sq {\n}\n\nfn main() {\n}\n", ":9: impl Shape for Sq still needs area()"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nimpl Shape for Sq {\n  fn area() -> int {\n    return 1\n  }\n}\n\nfn main() {\n}\n", ":10: Shape says fn area() -> float"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nimpl Shape for Sq {\n  fn area() -> float {\n    return 1.0\n  }\n\n  fn grow() {\n  }\n}\n\nfn main() {\n}\n", ":14: Shape has no grow(); a method of Sq's own goes in Sq"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nimpl Shape for Sq {\n  fn area() -> float {\n    return self.side\n  }\n}\n\nfn total<T: Shape>(x: T) -> float {\n  return x.area()\n}\n\nfn main() {\n  print(total(3))\n}\n", ":20: total() takes a Shape, and int is not one; write impl Shape for int"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nimpl Shape for Sq {\n  fn area() -> float {\n    return self.side\n  }\n}\n\nimpl Shape for Sq {\n  fn area() -> float {\n    return self.side\n  }\n}\n\nfn main() {\n}\n", ":15: Sq already has an impl of Shape"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nfn show(x: Shape) {\n}\n\nfn main() {\n}\n", ":9: Shape is a trait, not a type; to take anything that has it, write <T: Shape> and use T"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nimpl Nope for Sq {\n}\n\nfn main() {\n}\n", ":9: unknown trait 'Nope'"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nstruct Box<T> {\n  x: T\n}\n\nimpl Shape for Box {\n  fn area() -> float {\n    return 1.0\n  }\n}\n\nfn main() {\n}\n", ":13: Box is generic; write impl Shape for Box<T>"),
    ("trait Shape {\n  fn area() -> float\n}\n\nstruct Sq {\n  side: float\n}\n\nstruct Two<T: Shape> {\n  x: T\n}\n\nfn main() {\n  let t = Two(1)\n}\n", ":14: Two takes a Shape, and int is not one"),
    ('fn f()\n  uses { }\n{\n  write_file("/tmp/plank-fx", "x")\n}\nfn main() { f() }\n', ':2: f() says it uses nothing, but it can reach write_file(); that is files'),
    ('fn b() {\n  write_file("/tmp/plank-fx", "x")\n}\nfn a() { b() }\nfn f()\n  uses { network }\n{\n  a()\n}\nfn main() { f() }\n', 'only network, but it can reach write_file(), by way of a() and b(); that is files'),
    ('fn f()\n  uses { }\n{\n  let g = fn() {\n  write_file("/tmp/plank-fx", "x")\n  }\n  g()\n}\nfn main() { f() }\n', 'can reach write_file()'),
    ('fn b() {\n  write_file("/tmp/plank-fx", "x")\n}\nfn f() -> fn()\n  uses { }\n{\n  return b\n}\nfn main() { f() }\n', 'by way of b()'),
    ('struct T {\n  x: int\n  fn go() {\n  write_file("/tmp/plank-fx", "x")\n  }\n}\nfn f(t: T)\n  uses { }\n{\n  t.go()\n}\nfn main() { f(T(1)) }\n', 'by way of T.go()'),
    ('struct Box<T> {\n  x: T\n  fn go()\n    uses { }\n  {\n    print(run("ls"))\n  }\n}\nfn main() { Box(1).go() }\n', 'Box<int>.go() says it uses nothing, but it can reach run(); that is shell'),
    ('trait Pure {\n  fn go() -> int\n    uses { }\n}\nimpl Pure for int {\n  fn go() -> int {\n    return len(read_stdin())\n  }\n}\nfn main() { print(3.go()) }\n', 'int.go() says it uses nothing, but it can reach read_stdin(); that is input'),
    ('extern fn getpid() -> int\nfn f() -> int\n  uses { files, network }\n{\n  return getpid()\n}\nfn main() { print(f()) }\n', 'only files and network, but it can reach getpid(); that is C, which can do anything'),
    ('fn f()\n  uses { }\n{\n  spawn(fn() {\n  write_file("/tmp/plank-fx", "x")\n  })\n}\nfn main() { f() }\n', 'can reach write_file()'),
    ('struct H {\n  f: fn()\n}\nfn b() {\n  write_file("/tmp/plank-fx", "x")\n}\nfn f() -> H\n  uses { }\n{\n  return H(b)\n}\nfn main() { f() }\n', 'by way of b()'),
    ('fn a(n: int) { if n > 0 { b(n - 1) } }\nfn b(n: int) {\n  a(n)\n  print(input())\n}\nfn f()\n  uses { }\n{\n  a(3)\n}\nfn main() { f() }\n', 'input()'),
    ('fn b() -> int {\n  write_file("/tmp/plank-fx", "x")\n  return 1\n}\nfn f(n: int = b()) -> int\n  uses { }\n{\n  return n\n}\nfn g() -> int\n  uses { }\n{\n  return f()\n}\nfn main() { print(g()) }\n', 'g() says it uses nothing'),
    ('fn b() -> bool {\n  write_file("/tmp/plank-fx", "x")\n  return true\n}\nfn f()\n  uses { }\n  requires { b() }\n{\n}\nfn main() { f() }\n', 'by way of b()'),
    ('fn f()\n  uses { disk }\n{\n}\nfn main() { f() }\n', ":2: uses takes files, network, shell, input, memory, c, not 'disk'"),
    ('fn main() {\n  var n = 3\n  while n != 0\n    invariant { n > 1 }\n  {\n    n -= 1\n  }\n}\n', '4: this invariant does not hold'),
    ('fn main() {\n  var n = 3\n  while n != 0\n    decreases { n }\n  {\n    if n > 2 {\n      n -= 1\n    }\n  }\n}\n', '4: this decreases did not get smaller: 2, then 2'),
    ('fn main() {\n  var n = 3\n  while n != 0\n    decreases { n }\n  {\n    n -= 2\n  }\n}\n', '4: this decreases went below 0, to -1'),
    ('fn main() {\n  for i in 0..3\n    decreases { 3 - i }\n  {\n    print(i)\n  }\n}\n', '2: a range always ends, so this needs no decreases'),
    ('fn main() {\n  var n = 3\n  while n > 0\n    decreases { n }\n    decreases { n }\n  {\n    n -= 1\n  }\n}\n', '5: one decreases is enough'),
    ('fn main() {\n  var n = 3\n  while n > 0\n    decreases { n > 1 }\n  {\n    n -= 1\n  }\n}\n', '4: decreases takes an int, got bool'),
]
def english(plank, bad):
    """plank write, with a pretend model that answers from files and keeps what it was asked."""
    if not shutil.which("z3"):  # prover() has said so, and CI has it
        return
    d = os.path.realpath(tempfile.mkdtemp())
    model = f"n=$(ls {d}/asked* 2>/dev/null | wc -l | tr -d ' '); cat > {d}/asked$n; cat {d}/answer$n"
    def ask(*a, model=model, **env):
        clean = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "PLANK_WRITER", "PLANK_MODEL")}
        out = subprocess.run([plank, *a], capture_output=True, text=True, cwd=d, timeout=120, env={**clean, **({"PLANK_WRITER": model} if model else {}), **env})
        return f"{out.stdout}{out.stderr}exit {out.returncode}"
    def answers(*texts):
        for f in glob.glob(d + "/asked*") + glob.glob(d + "/answer*"):
            os.remove(f)
        for i, x in enumerate(texts):
            open(f"{d}/answer{i}", "w").write(x)
    def want(got, *parts):
        for p in parts:
            if p not in got:
                bad.append(f"plank write: wanted {p!r} in\n{got}")
    def put(name, text):
        open(f"{d}/{name}", "w").write(text)
    read = lambda name: open(f"{d}/{name}").read() if os.path.exists(f"{d}/{name}") else ""
    src = """import "shout.pk" as loud

fn slug(title: str) -> str
  ensures { result == result.lower() }
{
  "Lowercase the title, with a dash for every space."
}

fn main() {
  print(slug("Hello Big World"), loud.shout("hi"))
}
"""
    put("main.pk", src)
    put("shout.pk", 'fn shout(s: str) -> str {\n  "s in capitals."\n  "Then one exclamation mark."\n}\n')
    want(ask("main.pk"), "main.pk:3: slug is in English and has no Plank yet; run plank write main.pk", "shout.pk:1: shout is in English", "exit 1")
    want(ask("write", "main.pk", model=None), "needs a model: set ANTHROPIC_API_KEY", "exit 1")
    want(ask("write"), "need a .pk file", "exit 2")
    good = 'fn slug(title: str) -> str {\n  return title.lower().replace(" ", "-")\n}\n'
    loud = 'fn shout(s: str) -> str {\n  return s.upper() + "!"\n}\n'
    # a method that is not there, a promise not kept, another signature, then right; and the words around the code are dropped
    answers("```\n" + good.replace("lower", "lowercase") + "```", good.replace(".lower()", ""), good.replace("title: str", "t: str"), "Here it is:\n```plank\n" + good + "```\nDone.", loud)
    want(ask("write", "main.pk"), "wrote slug in main.written.pk, 3 lines", "wrote shout in shout.written.pk, 3 lines", "exit 0")
    want(read("asked0"), "fn slug(title: str) -> str\nensures { result == result.lower() }", "Lowercase the title", "fn loud.shout(s: str) -> str", ".lower() -> str")
    want(read("asked1"), "str has no method lowercase()")
    want(read("asked2"), "FAIL slug", "ensures")
    want(read("asked3"), "the first line has to be exactly: fn slug(title: str) -> str")
    if read("main.written.pk").count("Made by plank write") != 1:
        bad.append("plank write: the top of the file\n" + read("main.written.pk"))
    want(read("shout.written.pk"), "# s in capitals.\n# Then one exclamation mark.\n" + loud)
    want(ask("main.pk", model=None), "hello-big-world HI!\nexit 0")
    want(ask("fmt", "--check", "main.pk", "main.written.pk", "shout.written.pk"), "exit 0")
    want(ask("check", "main.pk"), "ok   slug: 200 random calls")
    want(ask("write", "main.pk", model=None), "everything in English has its Plank", "exit 0")
    # an edit by hand stays, and a mistake in it is found where it is
    put("main.written.pk", read("main.written.pk").replace('"-")', '"_")'))
    want(ask("main.pk"), "hello_big_world HI!")
    put("main.written.pk", read("main.written.pk").replace('"_")', "7)"))
    want(ask("main.pk"), "main.written.pk:4: ", "exit 1")
    # other words need other Plank, and a model that never gets there changes nothing
    put("main.pk", src.replace("every space", "each space"))
    before = read("main.written.pk")
    want(ask("main.pk"), "main.pk:3: the Plank for slug was made from other words; run plank write main.pk")
    answers(*["no idea"] * 9)
    want(ask("write", "main.pk"), "slug was still wrong after 4 tries", "exit 1")
    if read("main.written.pk") != before:
        bad.append("plank write left a mess in main.written.pk")
    answers(good)
    want(ask("write", "main.pk"), "wrote slug", "exit 0")
    # what reaches outside is pointed out and never run
    put("out.pk", 'fn tidy(dir: str) -> int\n  ensures { result >= 0 } {\n  "Remove the folder."\n}\n\nfn main() {\n  print("made")\n}\n')
    answers(f'fn tidy(dir: str) -> int {{\n  run("touch {d}/ran")\n  return -1\n}}\n')
    want(ask("write", "out.pk"), "wrote tidy", "note tidy can reach run(): read it before you run it", "exit 0")
    if os.path.exists(d + "/ran"):
        bad.append("plank write ran a function that can reach run()")
    # one that calls another still to be written is checked once both are there
    put("two.pk", 'fn twice(n: int) -> int\n  ensures { result == 2 * n } {\n  "Double it."\n}\n\nfn add(a: int, b: int) -> int {\n  "Add them."\n}\n\nfn main() {\n  print(twice(4))\n}\n')
    both = "fn twice(n: int) -> int {\n  return add(n, n)\n}\n", "fn add(a: int, b: int) -> int {\n  return a + b\n}\n"
    answers(*both)
    want(ask("write", "two.pk"), "wrote twice", "wrote add", "exit 0")
    if read("two.written.pk").count("Made by") != 1:
        bad.append("plank write: the top of the file\n" + read("two.written.pk"))
    os.remove(d + "/two.written.pk")
    answers(both[0], both[1].replace("+", "-"))
    want(ask("write", "two.pk"), "FAIL twice", "Delete twice from two.written.pk", "exit 1")
    # a contract about ints is proved or the answer is not kept: one that breaks it, one that may never end, one the
    # prover cannot read, one that leaves out why, and then the right one
    put("root.pk", 'fn root(n: int) -> int\n  requires { n >= 0 and n < 1000000 }\n  ensures { result * result <= n and (result + 1) * (result + 1) > n }\n{\n  "The whole part of the square root of n."\n}\n\nfn main() {\n  print(root(99))\n}\n')
    loop = "fn root(n: int) -> int {\n  var r = 0\n  while (r + 1) * (r + 1) <= n%s {\n    r += 1\n  }\n  return r\n}\n"
    keeps, ends = "\n    invariant { r >= 0 and r <= 1000 and r * r <= n }", "\n    decreases { n - r * r }\n "
    right = loop % (keeps + ends)
    answers("fn root(n: int) -> int {\n  return n / 2\n}\n", loop % (keeps + "\n "), "fn root(n: int) -> int {\n  let xs = [0]\n  return xs[0]\n}\n", loop % ends, right)
    want(ask("write", "root.pk"), "root was still wrong after 4 tries", "this decreases can go below 0", "plank write --checked", "exit 1")
    if os.path.exists(d + "/root.written.pk"):
        bad.append("plank write kept one that is not proved")
    want(read("asked0"), "This function is proved before it is kept", "requires { n >= 0 and n < 1000000 }")
    want(read("asked1"), "It breaks its contract:\nroot(7)\nroot.pk:3: root() ensures this\n  ensures { result * result <= n")
    want(read("asked2"), "nothing shows that it finishes")
    want(read("asked3"), "It is not proved:\nit uses a list")
    answers(loop % "", right)
    want(ask("write", "root.pk"), "wrote root in root.written.pk, 10 lines, proved for every input", "exit 0")
    want(ask("root.pk"), "9\nexit 0")
    want(ask("prove", "root.pk"), "ok   root: proved for every input\n", "exit 0")
    open(d + "/lesson.pk", "w").write(re.findall(r"^```\n(fn triangle.*?)^```", read("asked0"), re.M | re.S)[0])
    want(ask("prove", "lesson.pk"), "ok   triangle: proved for every input\n", "exit 0")  # what the model is taught is true
    # an edit that is not proved is pointed out, --checked settles for tries, and a machine with no prover says so first
    put("root.written.pk", read("root.written.pk").replace("r += 1", "r += 2"))
    want(ask("write", "root.pk"), "note root in root.written.pk is not proved", "exit 0")
    os.remove(d + "/root.written.pk")
    want(ask("write", "root.pk", PATH=d), "that takes Z3", "exit 1")
    answers(loop % "")
    want(ask("write", "--checked", "root.pk"), "checked on 200 calls, not proved", "exit 0")
    # one that calls itself says why it ends, over its body, and only once
    put("down.pk", 'fn down(n: int) -> int\n  requires { n >= 0 }\n  ensures { result == 0 }\n{\n  "Count down to 0, by calling itself."\n}\n\nfn main() {\n  print(down(9))\n}\n')
    down = "fn down(n: int) -> int%s {\n  return if n == 0 { 0 } else { down(n - 1) }\n}\n"
    answers(down % "", down % "\n  ensures { true }\n", down % "\n  decreases { n }\n")
    want(ask("write", "down.pk"), "wrote down in down.written.pk, 5 lines, proved for every input", "exit 0")
    want(read("asked2"), "leave out the ensures: the function has its own")
    want(ask("down.pk"), "0\nexit 0")
    # a file made to be imported, odd text, a generic function and JSON; what is asked names only what that file can use
    put("lib.pk", 'struct Box {\n  side: int\n}\n\nfn say<T>(x: T, n: int = 1) -> str {\n  "Put \\"x\\" in  \\\\ quotes # n times."\n  ""\n  "Done."\n}\n\nfn ages(text: str) -> [int] {\n  "The age of each."\n}\n')
    put("app.pk", 'import "lib.pk" as lib\n\nfn secret() -> int {\n  return 1\n}\n\nfn main() {\n  print(lib.say(7), lib.ages("[{\\"age\\": 3}]"))\n}\n')
    lib = 'fn say<T>(x: T, n: int) -> str {\n  return "\\"\\(x)\\""\n}\n', 'fn ages(text: str) -> [int] {\n  return json_parse(text).items().map(fn(j) => j.get("age").int())\n}\n'
    answers(*lib)
    want(ask("write", "lib.pk"), "wrote say", "wrote ages", "exit 0")
    want(ask("fmt", "--check", "lib.written.pk"), "exit 0")
    want(ask("app.pk"), '"7" [3]\nexit 0')
    os.remove(d + "/lib.written.pk")
    answers(*lib)
    want(ask("write", "app.pk"), "wrote say", "wrote ages", "exit 0")
    want(read("asked0"), "struct Box {", "fn ages(text: str) -> [int]", "  fn num() -> float", "  object(fields: [str: Json])", "  fn has(x: T) -> bool")
    if "secret" in read("asked0") or "lib." in read("asked0"):
        bad.append("plank write told lib.pk about app.pk\n" + read("asked0")[-600:])
    # code in another language: the C is run too, so a wrong answer is caught without a contract. Then a Markdown program
    c = "  ```c\n  while (b) {\n      long t = a % b;\n\n      a = b;  // } \"\n      b = t;\n  }\n  return a;\n  ```\n"
    page = "# Numbers\n\n````plank\nfn gcd(a: int, b: int) -> int\n  requires { a >= 0 and b >= 0 }\n{\n" + c + "}\n````\n\n```js\nnothing()\n```\n\n```plank\nfn vowels(s: str) -> int {\n  ```c\n  static int one(char c) { return strchr(\"aeiou\", c) != 0; }\n  int vowels(const char *s) {\n    int n = 0;\n    for (; *s; s++) n += one(*s);\n    return n;\n  }\n  ```\n}\n\nfn tail(xs: [str]) -> [str] {\n  \"This, but two:\"\n  ```python\n  def tail(xs):\n      return xs[-10:]\n  ```\n}\n\nfn main() {\n  print(gcd(12, 18), vowels(\"a plank\"), tail([\"a\", \"b\", \"c\"]))\n}\n```\n"
    put("page.md", page)
    want(ask("page.md"), "page.md:4: gcd is in English and has no Plank yet; run plank write page.md", "exit 1")
    gcd = "fn gcd(a: int, b: int) -> int {\n  return if b == 0 { %s } else { gcd(b, a %% b) }\n}\n"
    answers(gcd % "0", gcd % "a", "fn vowels(s: str) -> int {\n  return len(s.chars().filter(fn(c) => c in \"aeiou\"))\n}\n", "fn tail(xs: [str]) -> [str] {\n  return xs[max(0, len(xs) - 2)..]\n}\n")
    want(ask("write", "--checked", "page.md"), "wrote gcd in page.written.pk, 3 lines, checked on 200 calls, not proved, the same as the C on 200 calls", "wrote vowels in page.written.pk, 3 lines, the same as the C on 200 calls", "wrote tail in page.written.pk, 3 lines\n", "exit 0")
    want(read("asked0"), "```c\nwhile (b) {\n    long t = a % b;\n\n    a = b;", "The same answer for every argument")
    want(read("asked1"), "It does not do what the C does:\ngcd(", "the C gives ")
    want(ask("page.md"), '6 2 ["b", "c"]\nexit 0')
    want(ask("fmt", "--check", "page.written.pk"), "exit 0")
    put("days.pk", "fn day(y: int, m: int) -> int\n  requires { y >= 1600 and y < 4000 and m >= 1 and m <= 12 }\n{\n  ```c\n  return (y / 4 - y / 100 + m) % 7;\n  ```\n}\n\nfn main() {\n  print(day(2026, 12))\n}\n")
    answers("fn day(y: int, m: int) -> int {\n  return (y / 4 - y / 99 + m) % 7\n}\n", "fn day(y: int, m: int) -> int {\n  return (y / 4 - y / 100 + m) % 7\n}\n")
    want(ask("write", "--checked", "days.pk"), "wrote day in days.written.pk, 3 lines, checked on 200 calls, not proved, the same as the C on 200 calls")
    want(read("asked1"), "It does not do what the C does:\nday(")
    put("page.md", page.replace("      return xs", "    return xs"))  # an indent means something in Python
    want(ask("page.md"), "the Plank for tail was made from other words")
    put("odd.pk", "fn f(a: int) -> int {\n  ```c\n  return 10 / a;;; }\n  ```\n}\n\nfn main() {\n  print(f(1))\n}\n")
    answers("fn f(a: int) -> int {\n  return 10 / a\n}\n")
    want(ask("write", "odd.pk"), "not compared with the C: clang does not take the C as it stands", "exit 0")
    put("odd.pk", "fn f(s: str) -> str {\n  ```c\n  char *r = strdup(s);\n  if (strlen(r) > 3) r[3] = 0;\n  return r;\n  ```\n}\n\nfn g(a: int) -> int {\n  ```c\n  system(\"touch ran\");\n  return a;\n  ```\n}\n\nfn main() {\n  print(f(\"abcd\"), g(1))\n}\n")
    answers("fn f(s: str) -> str {\n  return s[..min(3, len(s))]\n}\n", "fn g(a: int) -> int {\n  return a\n}\n")
    want(ask("write", "--checked", "odd.pk"), "wrote f in odd.written.pk, 3 lines, the same as the C on 200 calls", "wrote g in odd.written.pk, 3 lines, not compared with the C: it reaches outside", "exit 0")
    if os.path.exists(d + "/ran"):
        bad.append("plank write ran C that starts a program")
    put("odd.pk", "fn f(a: int) -> int {\n  let b = 1\n  ```c\n  return a;\n  ```\n  return b\n}\n\nfn main() {\n  print(f(1))\n}\n")
    want(ask("odd.pk"), "odd.pk:3: a ``` block is all a function has", "exit 1")
    for text, why in (("```c\n  return a;\n}\n", "odd.pk:2: this ``` block never ends"), ("```c return a;\n  ```\n}\n", "odd.pk:2: a ``` block starts with a line that has only ```")):
        put("odd.pk", "fn f(a: int) -> int {\n  " + text)
        want(ask("odd.pk"), why, "exit 1")
        mine = subprocess.run(["./plank", "fmt", d + "/odd.pk"], capture_output=True, text=True)
        want(mine.stdout + mine.stderr, why)
    # English that is gone takes its Plank with it; a mistake elsewhere comes before any asking; methods cannot be English
    put("out.pk", 'fn main() {\n  print("made")\n}\n')
    want(ask("write", "out.pk"), "removed out.written.pk", "nothing here is in English")
    put("out.pk", 'fn f() -> int {\n  "One."\n}\n\nfn main() {\n  print(f() + "a")\n}\n')
    want(ask("write", "out.pk", model="false"), "out.pk:6: ", "exit 1")
    put("out.pk", 'struct A {\n  x: int\n  fn f() -> int {\n    "One."\n  }\n}\n\nfn main() {\n}\n')
    want(ask("out.pk"), "out.pk:3: a method cannot be in English yet", "exit 1")


# plank prove, on functions it can settle, ones that are wrong and ones it has to turn down. Arguments it says break a
# contract have to break it when the program really runs
PROVED = {"fold": "ok", "join": "ok", "wraps_bad": "FAIL", "bit": "ok", "shift_bad": "FAIL", "ten": "ok",
          "middle": "ok", "middle_wrong": "FAIL", "size": "ok", "size_wrong": "FAIL", "clamp": "ok", "percent": "ok", "backwards": "FAIL",
          "sign_times": "ok", "guarded": "ok", "unguarded": "FAIL", "days": "ok", "quarter_of": "ok", "only_small": "ok", "only_small_wrong": "FAIL",
          "swapped": "ok", "shadow": "ok", "even": "ok", "odd": "ok", "on_sand": "open", "doubled": "ok", "never": "skip", "looped": "open",
          "asks_forever": "skip", "half": "skip",
          "sum": "ok", "product": "ok", "nested": "ok", "gcd": "ok", "fact": "ok", "down": "ok", "endless": "ok", "weak_bad": "open", "start_bad": "FAIL",
          "step_bad": "open", "cont_bad": "open", "break_bad": "open", "inner_bad": "open", "return_bad": "open", "wrap_bad": "open", "down_bad": "open"}
def prover(plank):
    if not shutil.which("z3"):
        if os.environ.get("CI"):
            sys.exit("FAIL CI has to have z3")
        print("skip plank prove: z3 is not installed")
        return
    src = "tests/native/prove.pk"
    out = subprocess.run([plank, "prove", src], capture_output=True, text=True)
    got = {m[2]: m[1] for m in re.finditer(r"^(ok|FAIL|open|skip) +(\w+)", out.stdout, re.M)}
    broken = re.findall(r"^FAIL \w+\n +(.*)", out.stdout, re.M)
    calls = "".join(f"  try {{\n    {c}\n    print(\"fine\")\n  }} catch e {{\n    print(\"broke\")\n  }}\n" for c in broken)
    again = os.path.join(tempfile.mkdtemp(), "again.pk")
    lib = os.path.abspath("tests/native/lib/scale.pk")
    open(again, "w").write(open(src).read().split("fn main()")[0].replace("lib/scale.pk", lib).replace("-9223372036854775808", "-9223372036854775807 - 1") + "fn main() {\n" + calls.replace("-9223372036854775808", "-9223372036854775807 - 1") + "}\n")
    ran = subprocess.run([plank, again], capture_output=True, text=True)
    alone = subprocess.run([plank, "prove", "examples/fib.pk"], capture_output=True, text=True)
    ok = got == PROVED and out.returncode == 1 and ran.stdout.split() == ["broke"] * list(PROVED.values()).count("FAIL") and alone.returncode == 0 and "endless: proved for every input it finishes on" in out.stdout and "gcd: proved for every input\n" in out.stdout
    print(("ok   " if ok else "FAIL ") + f"plank prove settles {len(PROVED)} contracts, and the {len(broken)} it breaks do break")
    if not ok:
        print(out.stdout + out.stderr + ran.stdout + ran.stderr + alone.stdout + alone.stderr)
        sys.exit(1)


LISTS = {"at": "ok", "past": "ok", "off_by_one": "open", "grown": "ok", "forgets": "open", "halves": "ok", "first_word": "ok", "too_far": "open"}
ITSELF = {"lexer": 7, "types": 2, "loader": 2, "wasm": 6, "codegen": 1, "lsp": 1}  # how many promises each file of the compiler makes


def itself(plank):
    """plank prove follows how long lists are, and the compiler's own promises hold for every input."""
    if not shutil.which("z3"):
        return
    ask = lambda src: subprocess.run([plank, "prove", src], capture_output=True, text=True)
    out = ask("tests/native/lists.pk")
    got = {m[2]: m[1] for m in re.finditer(r"^(ok|FAIL|open|skip) +(\w+)", out.stdout, re.M)}
    if got != LISTS or "first_word: proved for every input it finishes on. Still checked as it runs: the index on line" not in out.stdout:
        sys.exit("FAIL plank prove tests/native/lists.pk\n" + out.stdout + out.stderr)
    for name, n in ITSELF.items():
        out = ask(f"compiler/{name}.pk")
        if out.returncode or re.findall(r"^\w+", out.stdout, re.M) != ["ok"] * n:
            sys.exit(f"FAIL plank prove compiler/{name}.pk, wanted {n} ok\n" + out.stdout + out.stderr)
    print(f"ok   the compiler proves {sum(ITSELF.values())} promises about itself, the whole lexer among them")


def stays(plank):
    """Every program of every release since 5.0, as it was then, still does what it did then."""
    tags = [v for v in subprocess.run(["git", "tag"], capture_output=True, text=True).stdout.split() if re.fullmatch(r"v\d+\.\d+\.\d+", v) and int(v[1:].split(".")[0]) >= 5]
    if "v5.0.0" not in tags:
        sys.exit("FAIL CI has to have the tags") if os.environ.get("CI") else print("skip programs from old releases: this copy has no git tags")
        return
    d, seen, jobs = tempfile.mkdtemp(), set(), []
    for tag in sorted(tags, key=lambda v: [int(n) for n in v[1:].split(".")]):
        os.mkdir(f"{d}/{tag}")
        held = subprocess.run(["git", "archive", tag, "examples", "tests", "lib", "apps"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "x", "-C", f"{d}/{tag}"], input=held, check=True)
        for p in sorted(p for g in ("examples/*.pk", "tests/*.pk", "tests/native/*.pk") for p in glob.glob(g, root_dir=f"{d}/{tag}") if not p.endswith(".written.pk")):
            out = f"{d}/{tag}/{p[:-3]}.out"
            want = open(out).read() if os.path.exists(out) else None
            if (p, open(f"{d}/{tag}/{p}").read(), want) not in seen:
                seen.add((p, open(f"{d}/{tag}/{p}").read(), want))
                jobs.append((tag, p, want))

    def ran(job):
        tag, p, want = job
        got = subprocess.run([os.path.abspath(plank), "run", p], capture_output=True, text=True, cwd=f"{d}/{tag}", stdin=subprocess.DEVNULL, timeout=120)
        return "" if (got.returncode == 0 if want is None else got.stdout == want) else f"{tag} {p}\n{got.stdout[-500:]}{got.stderr[-500:]}"
    with ThreadPoolExecutor(3) as pool:
        bad = [b for b in pool.map(ran, jobs) if b]
    if bad:
        sys.exit("FAIL these ran in an old release and do not now\n" + "\n".join(bad))
    print(f"ok   {len(jobs)} programs from {len(tags)} releases, back to 5.0, do what they did")


# the same programs as WebAssembly, compiled by the compiler as WebAssembly: what the landing and the book do.
# A page has no shell, no other computer and no second thread, so these say so instead
NOT_LIVE = {"tests/native/run_at_once.pk": "a command went wrong", "examples/interop.pk": "getpid", "examples/scripting.pk": "a browser has no shell", "examples/tuples.pk": "", "examples/packages.pk": "cannot fetch", "examples/world.pk": "",
            "tests/packages.pk": "cannot fetch", "tests/tuples.pk": "", "tests/native/tasks.pk": "one thread", "tests/native/uses.pk": "", "tests/native/uart.pk": "a page has no raw memory", "tests/native/ports.pk": "a page has no raw memory",
            "examples/agent.pk": "", "examples/ai.pk": "", "examples/toolfn.pk": ""}
HARNESS = """#include <stdio.h>
unsigned long long divisor(long long, long long); int uart_put(void *, unsigned char); int full(unsigned); void uart_start(void *, long long, long long);
unsigned short fold(unsigned short, unsigned short); signed char low(signed char, long long); short twice(unsigned char);
int ready(void) { static int n; return ++n % 3 == 0; }
short note(const char *text, unsigned char n) { printf("%s %d\\n", text, n); return -1; }
_Noreturn void plank_panic(const char *file, long long line, const char *why) { printf("%s:%lld: %s\\n", file, line, why); fflush(stdout); __builtin_trap(); }
int main(int c, char **v) {
    unsigned r[16] = {0};
    uart_start(r, 48000000, 115200);
    printf("%d %u %u %u %d %d\\n", uart_put(r, 200), r[0], r[9], r[10], full(32), full(~32u));
    printf("%d %d %d\\n", fold(65535, 2), low(-100, 3), twice(200));
    fflush(stdout);
    if (c == 2) low(1, 0);
    if (c == 3) low(1, 9);
    if (c == 4) uart_put(0, 1);
}
"""
BARE = """extern fn ready() -> bool

extern fn note(text: str, n: u8) -> i16

fn fold(a: u16, b: u16) -> u16 {
  let sum = int(a) + int(b)
  return u16(bit_and(sum, 0xFFFF) + shift_right(sum, 16))
}

fn low(n: i8, d: int) -> i8 {
  assert(d != 9)
  return i8(int(n) / d)
}

fn twice(n: u8) -> i16 {
  while not ready() {
  }
  return note("twice", n * 2)
}

fn main() {
  print("left out")
}
"""
def bare(plank):
    """--bare: an object file for four kinds of machine that needs nothing but what it names, linked into plain C."""
    d = tempfile.mkdtemp()
    open(d + "/small.pk", "w").write(BARE)
    open(d + "/main.c", "w").write(HARNESS)
    files = {"small": d + "/small.pk", "uart": "tests/native/uart.pk"}
    for target in ("", "aarch64-none-elf", "x86_64-none-elf", "i386-none-elf"):
        for name, src in files.items():
            out = f"{d}/{name}{target}.o"
            got = subprocess.run([plank, "build", "--bare", src, "-o", out] + (["--target", target] if target else []), capture_output=True, text=True)
            if got.returncode:
                sys.exit(f"FAIL --bare {name} {target}\n{got.stderr}")
            if target in ("", "aarch64-none-elf", "x86_64-none-elf"):  # 32 bits divide an int with a helper, as C does
                wants = {w.lstrip("_") for w in subprocess.run(["nm", "-u", out], capture_output=True, text=True).stdout.replace(" U ", " ").split() if not w.endswith(":")}
                if not wants <= {"ready", "note", "plank_panic"}:
                    sys.exit(f"FAIL --bare {name} {target} needs {wants}")
    subprocess.run(["clang", "-w", d + "/main.c", d + "/small.o", d + "/uart.o", "-o", d + "/main"], check=True)
    first = "1 200 26 3 1 0\ntwice 144\n2 -33 -1\n"
    want = [first, first + f"{d}/small.pk:12: division by zero\n", first + f"{d}/small.pk:11: assertion failed\n", first + "tests/native/uart.pk:27: uart_put() requires this\n"]
    for n, w in enumerate(want):
        got = subprocess.run([d + "/main"] + ["x"] * n, capture_output=True, text=True).stdout
        if got != w:
            sys.exit(f"FAIL --bare in C: wanted\n{w}got\n{got}")
    for body, why in (("let xs = [1]", "no structs, lists"), ("print(1)", "this needs Plank's runtime, and --bare has none"), ("try {\n  } catch err {\n  }", "this needs Plank's runtime")):
        open(d + "/no.pk", "w").write(f"fn f() {{\n  {body}\n}}\n")
        got = subprocess.run([plank, "build", "--bare", d + "/no.pk"], capture_output=True, text=True)
        if got.returncode != 1 or "no.pk:2: " not in got.stderr or why not in got.stderr:
            sys.exit(f"FAIL --bare lets {body} through\n{got.stderr}")
    for src, want in {files["uart"]: "ok ok ok ok", "tests/native/ports.pk": "ok ok open"}.items() if shutil.which("z3") else ():
        proved = subprocess.run([plank, "prove", src], capture_output=True, text=True)
        if re.findall(r"^(ok|FAIL|open|skip) ", proved.stdout, re.M) != want.split() or proved.returncode != ("open" in want):
            sys.exit(f"FAIL plank prove {src}, wanted {want}\n" + proved.stdout + proved.stderr)
    print("ok   --bare: a proved driver and its friends link into C with no runtime, for 4 targets")


def bounds(plank):
    """--proved: which index checks go, which stay, and that the program does the same thing."""
    if not shutil.which("z3"):
        return
    src, exe = "tests/native/bounds.pk", tempfile.mkdtemp() + "/bounds"
    got = subprocess.run([plank, "build", "--proved", src, "-o", exe], capture_output=True, text=True)
    stay = [str(n) for n, l in enumerate(open(src), 1) if l.rstrip().endswith("# checked")]
    want = f"{src}: 13 of 21 index checks are proved and gone; still checked on line {', '.join(stay)}\n"
    ran = subprocess.run([exe], capture_output=True, text=True) if got.returncode == 0 else got
    if got.stderr != want or ran.stdout != "ok\n":
        sys.exit(f"FAIL --proved\nwanted {want}got {got.stderr}{ran.stdout}{ran.stderr}")
    no = subprocess.run([plank, "build", "--proved", "--bare", src], capture_output=True, text=True)
    if no.returncode != 2 or "--proved is for a normal binary" not in no.stderr:
        sys.exit(f"FAIL --proved --bare\n{no.stderr}")
    print("ok   --proved: 13 of 21 index checks go, and the 8 that are needed stay")


def live(plank):
    if not shutil.which("node"):
        sys.exit("FAIL CI has to have node") if os.environ.get("CI") else print("skip Plank in a page: node is not installed")
        return
    stale = subprocess.run([sys.executable, "tools/gen-live.py", "--check"], capture_output=True, text=True)
    if stale.returncode:
        sys.exit("FAIL " + stale.stderr.strip())
    d = tempfile.mkdtemp()
    wasm = os.path.join(d, "compiler.wasm")
    subprocess.run([plank, "build", "compiler/plank.pk", "-o", wasm], check=True, capture_output=True)
    libs = {p: open(p).read() for g in ("examples/lib/*.pk", "tests/lib/*.pk", "tests/native/lib/*.pk", "tests/native/*.written.pk", "lib/*.pk") for p in glob.glob(g)}
    ask, want = {}, {}
    for p in sorted(glob.glob("examples/*.pk") + glob.glob("tests/*.pk") + glob.glob("tests/native/*.pk")):
        if not p.endswith(".written.pk"):
            ask[p] = {p: open(p).read(), **libs}
            out = p[:-3] + ".out"
            want[p] = [0, open(out).read() if os.path.exists(out) else "ok\n"]
    for src, said in LATE:
        if "spawn" not in src and "parallel" not in src:
            ask[said] = {"dev/stdin": src}
            want[said] = said.replace("/dev/stdin", "dev/stdin")
    ran = subprocess.run(["node", "tests/live.mjs", wasm], input=json.dumps(ask), capture_output=True, text=True, timeout=300)
    if ran.returncode:
        sys.exit("FAIL Plank in a page\n" + ran.stderr[-2000:])
    got = json.loads(ran.stdout)
    bad = [k for k in want if (NOT_LIVE[k] not in got[k][1] if k in NOT_LIVE else got[k][0] != 1 or want[k] not in got[k][1] if isinstance(want[k], str) else got[k] != want[k])]
    print(("FAIL " if bad else "ok   ") + f"Plank in a page: {len(want) - len(NOT_LIVE)} programs and errors come out the same as WebAssembly")
    for k in bad:
        print(k, got[k], "wanted", NOT_LIVE.get(k, want[k]))
    if bad:
        sys.exit(1)


def newer(plank):
    bad, files = [], [f for f in sorted(glob.glob("tests/native/*.pk")) if not f.endswith(".written.pk")]
    for src in files:
        exe = os.path.join(tempfile.mkdtemp(), "t")
        made = subprocess.run([plank, "build", src, "-o", exe], capture_output=True, text=True)
        for env in ({}, {"PLANK_GC": "4000"}, {"PLANK_GC": "4000"}, {"PLANK_GC": "4000"}):
            out = made if made.returncode else subprocess.run([exe], capture_output=True, text=True, timeout=120, env={**os.environ, **env})
            if made.returncode or out.returncode or out.stdout != "ok\n":
                bad.append(f"{src} {env}\n{out.stdout}{out.stderr}")
                break
    for src, want in LATE:
        out = subprocess.run([plank, "run", "/dev/stdin"], input=src, capture_output=True, text=True, timeout=60)
        if out.returncode != 1 or want not in out.stdout + out.stderr:
            bad.append(f"wanted {want}\n{out.stdout}{out.stderr}")
    # plank lock pins a package to a commit; after that nothing else will do
    d = os.path.realpath(tempfile.mkdtemp())
    os.mkdir(d + "/src")
    uses = lambda tag, name="a": open(f"{d}/src/{name}.pk", "w").write(f'import "github.com/nulljosh/plank@{tag}/examples/lib/money.pk" as money\n\nfn main() {{\n  print(money.dollars(3.0))\n}}\n')
    ask = lambda *a: (lambda o: o.stdout + o.stderr)(subprocess.run([os.path.abspath(plank), *a], capture_output=True, text=True, cwd=d))
    uses("v3.1.0")
    uses("v4.0.0", "b")
    pin = "github.com/nulljosh/plank@v3.1.0 a4233db5de9eb5e6e91fbed781110e755bb65221\n"
    steps = [(("lock", "src/a.pk"), "src/plank.lock pins 1 package"), (("src/a.pk",), "$3.00\n"), (("src/b.pk",), "src/b.pk:1: github.com/nulljosh/plank@v4.0.0 is not in plank.lock; run plank lock src/b.pk"),
             (("lock", "src/b.pk"), "pins 2 packages"), (("src/b.pk",), "$3.00\n"), (("lock", "--update", "src/a.pk"), "pins 2 packages"), (("lock",), "need a .pk file"), (("lock", "no.pk"), "there is no no.pk")]
    for line, want in steps:
        if want not in (got := ask(*line)):
            bad.append(f"plank {' '.join(line)}: wanted {want}\n{got}")
    if pin not in open(d + "/src/plank.lock").read():
        bad.append("plank.lock does not pin v3.1.0 to its commit")
    open(d + "/src/plank.lock", "w").write(pin.replace("a4233db5de9eb5e6e91fbed781110e755bb65221", "0" * 40))
    if "cannot fetch" not in (got := ask("src/a.pk")):
        bad.append("a build did not use the commit in plank.lock\n" + got)
    open(d + "/src/plank.lock", "w").write("what\n")
    if "is not one plank wrote" not in (got := ask("src/a.pk")):
        bad.append("a broken plank.lock\n" + got)
    english(os.path.abspath(plank), bad)
    print(("FAIL " if bad else "ok   ") + f"plank write, plank.lock, traits, and tasks, channels and dict keys: {len(files)} programs, {len(LATE)} errors")
    if bad:
        print("\n".join(bad))
        sys.exit(1)

# the VS Code extension goes out with the plank it was tested with
import json
ext = json.load(open("editors/vscode/package.json"))["version"]
if ext != re.search(r'^VERSION = "(.*)"', open("plank.py").read(), re.M).group(1):
    sys.exit(f"FAIL editors/vscode/package.json says {ext}; give it plank.py's version")

if PLANK != "./plank":
    editor(PLANK)
    prover(PLANK)
    newer(PLANK)
    bare(PLANK)
    bounds(PLANK)
    itself(PLANK)
    stays(PLANK)
    live(PLANK)
    print(f"all good: {PLANK}")
    sys.exit(0)

# self-hosting, step by step: compiler/plank.pk lexes and parses every .pk in the repo, itself included, exactly as plank.py does
stale = subprocess.run([sys.executable, "tools/gen-embed.py", "--check"], capture_output=True, text=True)
print(("FAIL " if stale.returncode else "ok   ") + "compiler/embed.pk is current")
if stale.returncode:
    print(stale.stderr); sys.exit(1)
selfc = os.path.join(tempfile.mkdtemp(), "plankc")
built = subprocess.run(["./plank", "build", "compiler/plank.pk", "-o", selfc], capture_output=True, text=True)
files = sorted(glob.glob("**/*.pk", recursive=True))
want = subprocess.run(["./plank", "tokens"] + files, capture_output=True, text=True).stdout
got = subprocess.run([selfc, "tokens"] + files, capture_output=True, text=True).stdout if built.returncode == 0 else built.stderr
want_ast = subprocess.run(["./plank", "ast"] + files, capture_output=True, text=True).stdout
got_ast = subprocess.run([selfc, "ast"] + files, capture_output=True, text=True).stdout if built.returncode == 0 else ""
ok = built.returncode == 0 and got == want and got_ast == want_ast
if got == want and got_ast != want_ast:
    want, got = want_ast, got_ast  # show the tree diff
print(("ok   " if ok else "FAIL ") + f"compiler/plank.pk lexes and parses {len(files)} files like plank.py ({want.count(chr(10)) - len(files)} tokens, same trees)")
if not ok:
    import difflib
    print("".join(list(difflib.unified_diff(want.splitlines(True), got.splitlines(True), "plank.py", "plank.pk"))[:40]))
    sys.exit(1)

# and it compiles: every program runs exactly like plank.py's build, and every bad program gets the same error
tmp = tempfile.mkdtemp()
rt_c, rt_o = os.path.join(tmp, "runtime.c"), os.path.join(tmp, "runtime.o")
with open(rt_c, "w") as f:
    f.write(re.search(r'^RUNTIME = r"""(.*?)"""', open("plank.py").read(), re.S | re.M).group(1))
subprocess.run(["clang", "-O2", "-w", "-c", rt_c, "-o", rt_o], check=True)

def self_run(i, src, text=None, env={}):
    """Compile src with plank.pk and run it: (state, what it said), where state is "refused", "bad IR" or the exit code."""
    out = subprocess.run([selfc, "emit", src], input=text, capture_output=True, text=True, env={**os.environ, **env})
    if out.returncode:
        return "refused", out.stdout + out.stderr
    ll, exe = os.path.join(tmp, f"{i}.ll"), os.path.join(tmp, f"{i}")
    with open(ll, "w") as f:
        f.write(out.stdout)
    link = subprocess.run(["clang", "-O2", "-w", ll, rt_o, "-o", exe, "-lm"], capture_output=True, text=True)
    if link.returncode:
        return "bad IR", link.stderr
    ran = subprocess.run([exe], capture_output=True, text=True, env={**os.environ, **env})
    return ran.returncode, ran.stdout + ran.stderr

def self_program(job):
    i, (src, env) = job
    state, got = self_run(i, src, env=env)
    want = open(src[:-3] + ".out").read() if not src.startswith("tests/") else "ok\n"
    return src, state, state == 0 and got == want, got

def self_error(job):
    i, (src, want) = job
    if "C library" in want:  # only the link can know
        out = subprocess.run([selfc, "build", "/dev/stdin", "-o", os.path.join(tmp, "bad")], input=src, capture_output=True, text=True)
        return want, "link", out.returncode == 1 and want in out.stderr, out.stderr
    state, got = self_run(f"bad{i}", "/dev/stdin", src)
    return want, state, state in ("refused", 1) and want in got, got

with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
    ran = []
    for env in ({}, {"PLANK_GC": "4000"}):  # a round at a time, as above
        ran += pool.map(self_program, enumerate([(p, env) for p in programs], len(ran)))
    bad = list(pool.map(self_error, enumerate(BAD)))
wrong = [(src, state, got) for src, state, ok, got in ran if not ok] + [("error" + want, state, got) for want, state, ok, got in bad if not ok]
print(("FAIL " if wrong else "ok   ") + f"compiler/plank.pk compiles {len(programs)} programs, twice, and gets {len(BAD)} errors right")
for name, state, got in wrong:
    print(f"  {name}: {state}\n{got[:600]}")
if wrong:
    sys.exit(1)

editor(selfc)
prover(selfc)
newer(selfc)
bare(selfc)
bounds(selfc)
itself(selfc)
stays(selfc)
live(selfc)

# one run shows every mistake, and a mistake is told once: what only follows from it stays quiet
MANY = """struct P {
  x: int
  y: Nope
}

struct Q {
  x: int
  fn twice() -> int {
    return self.z * 2
  }
}

fn half(x: int) -> int {
  let y = x / "2"
  let z = y + 1
  print(z, y)
  return z
}

fn broken(x int) {
  return 1
}

fn uses(p: P) -> int {
  return p.x
}

fn main() {
  let a: int = "one"
  print(a + 1)
  print(who, who)
  print(who + 1)
  if half("3") == 1 {
    let q = Q(1)
    print(q.w)
    break
  }
  if nothing {
    print(1 + 1.0)
  }
  let f = fn(x: int) => x + "s"
  print(f(1))
  for i in 5 {
    print(i)
    a = 3
  }
  broken(3)
  uses(3)
  let xs = [1, 2].map(fn(x) => x + later)
  print(xs)
  return 5
}
"""
WANT = """1: unknown type 'Nope'
9: Q has no field 'z', it has x
14: int / str: types must match, use str()
20: expected ':', got 'int'
29: 'a' is declared int but assigned str
31: unknown variable 'who'
33: half() 'x' should be int, got str
35: Q has no field 'w', it has x
36: break outside a loop
38: unknown variable 'nothing'
39: int + float: types must match, use int() or float()
41: int + str: types must match, use str()
43: for ... in needs a list or a range, got int
45: 'a' is a let, use var to reassign it
49: unknown variable 'later'
51: this function returns nothing, so return cannot carry a int
"""
piles = [("many", WANT, MANY), ("20 and a count", "and 5 more\n", "fn main() {\n" + "".join(f"  print({n} + 1.5)\n" for n in range(25)) + "}\n")]
piles += [(want, None, src) for src, want in BAD]
wrong = []
for name, want, src in piles:
    said = subprocess.run([selfc, "emit", "/dev/stdin"], input=src, capture_output=True, text=True).stderr.replace("/dev/stdin:", "")
    if (want is None and said.count("\n") > 1) or (name == "many" and said != want) or (name[0] == "2" and (said.count("\n") != 21 or not said.endswith(want))):
        wrong.append((name, said))
print(("FAIL " if wrong else "ok   ") + f"compiler/plank.pk shows every mistake in one run, and {len(BAD)} single ones once")
for name, said in wrong:
    print(f"  {name}\n{said}")
if wrong:
    sys.exit(1)

# the landing's program with mistakes gets exactly the answer printed beside it
import html
page = open("site/index.html").read()
src = html.unescape(re.search(r'id="badSrc"[^>]*>(.*?)</pre>', page, re.S).group(1))
want = "".join(f"{n}: {html.unescape(said)}\n" for n, said in re.findall(r"<li [^>]*><i>(\d+)</i><span>(.*?)</span></li>", page))
got = subprocess.run([selfc, "emit", "/dev/stdin"], input=src, capture_output=True, text=True).stderr.replace("/dev/stdin:", "")
marked = re.search(r'data-bad="([\d ]*)"', page).group(1).split()
ok = got == want and marked == [line.split(":")[0] for line in got.splitlines()]
print(("ok   " if ok else "FAIL ") + "landing shows what Plank says about its mistakes")
if not ok:
    print(got)
    sys.exit(1)

# the same command line gives the same output, errors and exit code from both
box = tempfile.mkdtemp()
for name, body in {"echo": 'print(args(), input("? "))\n  exit(int(args()[0]))', "crash": 'print("x")\n  throw "no"', "unknown": "print(nope)",
                   "all/a": 'print("ok")', "all/b": 'print("a\\nb")', "all/c": "print(x)", "all/d": 'throw "bad"', "all/e": "exit(3)"}.items():
    os.makedirs(os.path.join(box, "all"), exist_ok=True)
    open(os.path.join(box, name + ".pk"), "w").write("fn main() {\n  " + body + "\n}\n")
os.mkdir(os.path.join(box, "empty"))
at = lambda name: os.path.join(box, name)
lines = [["run", at("echo.pk"), "7", "a b", "it's"], [at("echo.pk"), "0", "-x"], ["run", at("echo.pk"), "5", "-o", at("kept")], ["run", at("crash.pk")],
         ["run", at("unknown.pk")], ["run", "nope.pk"], ["run"], ["emit"], ["build", "nope.pk"], ["build", at("crash.pk")], ["build", at("crash.pk"), "--static", "-o", at("still")],
         ["test", at("all")], ["test", at("all/")], ["test", at("empty")], ["test", at("none")], ["doc"], ["doc", "sleep"], ["doc", "nope", "run"],
         ["check", "tests/contracts.pk", "examples/contracts.pk"], ["check", odd], ["check", at("crash.pk")], ["check", at("unknown.pk")], ["check", "nope.pk"], ["check"],
         ["fmt", "--check"], ["fmt", "nope.pk"], ["tokens", "nope.pk"], ["ast", at("crash.pk")], ["--version"], ["--help"], []]
def both(line):
    return [(r.returncode, r.stdout, r.stderr) for r in (subprocess.run([exe] + line, input="typed\n", capture_output=True, text=True) for exe in ("./plank", selfc))]
differ = [(line, *got) for line, got in ((line, both(line)) for line in lines) if got[0] != got[1]]
print(("FAIL " if differ else "ok   ") + f"compiler/plank.pk answers {len(lines)} command lines like plank.py")
for line, old, new in differ:
    print(f"  {line}\n    plank.py {old}\n    plank.pk {new}")
if differ:
    sys.exit(1)

# and a conversation: a struct, an error at each stage, a block over several lines, the end of input with and without exit
talks = [script, "", "exit\n", "1 + 1",
         "var x = 1\nx += 2\nx == 3\n\nfor i in 0..2 {\n  print(i)\n}\nstruct P {\n  x: int\n}\nlet p = P(4)\np.x = 8\np\n[1][5]\nthrow \"no\"\n\"h\u00e9 \\(x)\"\nfn bad( {\n}\n}\nquit\nx\n"]
heard = [[(r.returncode, r.stdout, r.stderr) for r in (subprocess.run([exe, "repl"], input=t, capture_output=True, text=True) for exe in ("./plank", selfc))] for t in talks]
ok = all(a == b for a, b in heard) and "P(x: 8)" in heard[-1][0][1]
print(("ok   " if ok else "FAIL ") + f"compiler/repl.pk holds {len(talks)} conversations like plank.py")
if not ok:
    for a, b in heard:
        if a != b or "P(x: 8)" not in heard[-1][0][1]:
            print("plank.py", a, "\nplank.pk", b)
    sys.exit(1)

# plank fmt, on files that need it: every .pk with its indents gone, blank lines doubled, comments dropped in and short
# blocks pulled onto one line. Some stop parsing, and then both have to say the same thing
import random
random.seed(1)
def mess(src):
    out, lines, i = [], src.split("\n"), 0
    while i < len(lines):
        line, plain = lines[i].strip(), '"' not in lines[i] and "#" not in lines[i]
        if random.random() < 0.15:
            out.append(random.choice(["", "", "# note"]))
        if plain and line.endswith("{") and i + 2 < len(lines) and lines[i + 2].strip() == "}" and "#" not in lines[i + 1] and random.random() < 0.6:
            line, i = f"{line} {lines[i + 1].strip()} }}", i + 2
        if plain and line and random.random() < 0.1:
            line += "  # tail"
        out.append(line)
        i += 1
    return "\n".join(out)
def tidy(job):
    i, src = job
    out = []
    for which, exe in (("py", os.path.abspath("plank")), ("pk", selfc)):
        home = os.path.join(box, which)
        os.makedirs(home, exist_ok=True)
        with open(os.path.join(home, f"{i}.pk"), "w") as f:
            f.write(src)
        ran = subprocess.run([exe, "fmt", f"{i}.pk"], cwd=home, capture_output=True, text=True)
        out.append((ran.returncode, ran.stdout, ran.stderr, open(os.path.join(home, f"{i}.pk")).read()))
    return out
messy = [(f"{n}-{i}", mess(open(p).read())) for i, p in enumerate(files) if not p.endswith("embed.pk") for n in range(2)]
with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
    tidied = list(pool.map(tidy, messy))
differ = [(name, old, new) for (name, _), (old, new) in zip(messy, tidied) if old != new]
refused = sum(old[0] != 0 for old, _ in tidied)
ok = not differ and refused < len(messy) / 4
print(("ok   " if ok else "FAIL ") + f"compiler/fmt.pk tidies {len(messy)} messy files like plank.py ({refused} refused by both)")
for name, old, new in differ[:4]:
    import difflib
    print(name, old[:3], new[:3])
    print("\n".join(list(difflib.unified_diff(old[3].split("\n"), new[3].split("\n"), "plank.py", "fmt.pk", lineterm=""))[:20]))
if not ok:
    sys.exit(1)

# the fixed point: plank.py builds plank.pk, that builds plank.pk, and that one writes the same IR the first did
stage2 = os.path.join(tmp, "stage2")
made = subprocess.run([selfc, "build", "compiler/plank.pk", "-o", stage2], capture_output=True, text=True)
first = subprocess.run([selfc, "emit", "compiler/plank.pk"], capture_output=True, text=True).stdout
again = subprocess.run([stage2, "emit", "compiler/plank.pk"], capture_output=True, text=True).stdout if made.returncode == 0 else made.stderr
ok = made.returncode == 0 and len(first) > 100000 and first == again
print(("ok   " if ok else "FAIL ") + f"compiler/plank.pk compiles itself, and the copy writes the same {first.count(chr(10))} lines of IR")
if not ok:
    print(again[:600])
    sys.exit(1)

# every program in the book compiles, prints what the book says, and is formatted; the book page is current
book = subprocess.run([sys.executable, "tools/gen-book.py", "--check"], capture_output=True, text=True, env={**os.environ, "PLANK": selfc})
print(("ok   " if book.returncode == 0 else "FAIL ") + "the book: " + book.stdout.strip().splitlines()[-1])
if book.returncode:
    print(book.stdout); sys.exit(1)

# the landing demo must match the compiler's real output
timed = subprocess.run([sys.executable, "tools/gen-bench.py", "--check"], capture_output=True, text=True)
print("ok   the benchmark page is current" if timed.returncode == 0 else "FAIL " + timed.stderr)
if timed.returncode:
    sys.exit(1)
fresh = subprocess.run([sys.executable, "tools/gen-demo.py", "--check"], capture_output=True, text=True)
print(("ok   " if fresh.returncode == 0 else "FAIL ") + "site/demo.js is current")
sys.exit(1 if fresh.returncode else 0)
