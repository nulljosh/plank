"""What plank prove calls ok has to hold when the program runs.

Random functions are run first, to see what they give. Each then gets a contract that was true of those runs, sometimes
off by one, and the prover is asked. Every ok is run again on edge values and random ones, and must not throw. Every FAIL
is run on the arguments it names, and must. Then lists: a build with --proved, which leaves checks out, has to print what
a build with them prints.

`python3 tools/soundness.py PLANK [--batches N] [--seed S]`. PLANK is a native plank: plank.py has no prover."""

import argparse, os, random, re, subprocess, sys, tempfile

SIZES = {"int": (-2**63, 2**63 - 1), "u8": (0, 255), "u16": (0, 65535), "u32": (0, 2**32 - 1),
         "i8": (-128, 127), "i16": (-32768, 32767), "i32": (-2**31, 2**31 - 1)}
EDGES = [-2**63, -2**63 + 1, -2**31, -1000, -128, -8, -2, -1, 0, 1, 2, 3, 7, 8, 63, 64, 100, 127, 128, 200, 255, 1000,
         65535, 2**31, 2**63 - 2, 2**63 - 1]


def value(r, ty):
    if ty == "bool":
        return r.choice([True, False])
    low, high = SIZES[ty]
    near = [v for v in EDGES + [low, low + 1, high - 1, high] if low <= v <= high]
    return r.choice(near) if r.random() < 0.8 else r.randint(low, high)


def say(v):
    """A value as Plank writes it. The smallest int has no literal."""
    if isinstance(v, bool):
        return "true" if v else "false"
    return "(-9223372036854775807 - 1)" if v == -2**63 else str(v)


def lit(v, ty):
    return say(v) if ty in ("int", "bool") else f"{ty}({say(v)})"


class Body:
    def __init__(self, r, params, helpers):
        self.r, self.helpers, self.names = r, helpers, 0
        self.env = [(n, t, False) for n, t in params]  # name, type, can be assigned

    def fresh(self, p):
        self.names += 1
        return f"{p}{self.names}"

    def var(self, ty, write=False):
        found = [n for n, t, w in self.env if t == ty and (w or not write)]
        return self.r.choice(found) if found else None

    def num(self, ty, d):
        r = self.r
        if d <= 0 or r.random() < 0.3:
            v = self.var(ty)
            if v and r.random() < 0.75:
                return v
            return lit(value(r, ty) if r.random() < 0.3 else r.randint(0, 9), ty)
        a, b = self.num(ty, d - 1), self.num(ty, d - 1)
        kind = r.choice(["+", "-", "*", "+", "-", "/", "%", "abs", "min", "max", "bits", "not", "shift", "if", "cast", "call", "plain"])
        if kind in "+-*":
            return f"({a} {kind} {b})"
        if kind == "plain":  # a bare number takes the size of what is next to it
            v = self.var(ty)
            return f"({v} {r.choice('+-*')} {r.randint(1, 100)})" if v else a
        if kind in "/%":
            if r.random() < 0.7:
                b = lit(r.choice([1, 2, 3, 7, 10] + ([-1, -3] if SIZES[ty][0] < 0 else [])), ty)
            return f"({a} {kind} {b})"
        if kind == "abs":
            return f"abs({a})"
        if kind in ("min", "max"):
            return f"{kind}({a}, {b})"
        if kind == "bits":
            return f"bit_{r.choice(['and', 'or', 'xor'])}({a}, {b})"
        if kind == "not":
            return f"bit_not({a})"
        if kind == "shift":
            by = str(r.randint(0, 63 if ty == "int" else 7))
            if r.random() < 0.15:
                by = self.var("int") or by
            return f"shift_{r.choice(['left', 'right'])}({a}, {by})"
        if kind == "if":
            return f"(if {self.cond(d - 1)} {{ {a} }} else {{ {b} }})"
        if kind == "cast":
            other = r.choice([t for t in SIZES if t != ty])
            if ty == "int":
                return f"int({self.num(other, d - 1)})"
            return f"{ty}({self.num('int', d - 1)})"
        fits = [h for h in self.helpers if h[2] == ty]
        if fits:
            name, args, _ = r.choice(fits)
            return f"{name}({', '.join(self.num(t, d - 1) for t in args)})"
        return a

    def cond(self, d):
        r = self.r
        if d <= 0 or r.random() < 0.5:
            v = self.var("bool")
            if v and r.random() < 0.3:
                return v
            ty = r.choice(["int", "int", "int", "u8", "i8", "u32"])
            return f"({self.num(ty, d - 1)} {r.choice(['<', '<=', '>', '>=', '==', '!='])} {self.num(ty, d - 1)})"
        if r.random() < 0.3:
            return f"(not {self.cond(d - 1)})"
        return f"({self.cond(d - 1)} {r.choice(['and', 'or'])} {self.cond(d - 1)})"

    def expr(self, ty, d=3):
        return self.cond(d) if ty == "bool" else self.num(ty, d)

    def block(self, ret, n, d, pad):
        here = len(self.env)
        out = [line for _ in range(n) for line in self.stmt(ret, d, pad)]
        del self.env[here:]
        return out

    def match_value(self, ty, pad):
        on = self.num(self.r.choice(["int", "u8"]), 1)
        arms = " ".join(f"{p} {{ {self.expr(ty, 1)} }}" for p in ["0", "1, 2", "else"])
        return f"match {on} {{ {arms} }}"

    def stmt(self, ret, d, pad):
        r = self.r
        kind = r.choice(["let", "var", "set", "if", "match", "value", "early", "loop", "while", "guard"])
        ty = r.choice(["int", "int", "int", "u8", "i8", "u16", "i32", "u32", "bool"])
        if kind in ("let", "var"):
            name = self.fresh("x")
            line = f"{pad}{kind} {name}: {ty} = {self.expr(ty)}"
            self.env.append((name, ty, kind == "var"))
            return [line]
        if kind == "value":
            name = self.fresh("m")
            line = f"{pad}let {name} = {self.match_value(ty, pad)}"
            self.env.append((name, ty, False))
            return [line]
        if kind == "set":
            v = self.var(ty, write=True)
            if not v:
                return []
            op = r.choice(["=", "+=", "-=", "*="]) if ty != "bool" else "="
            return [f"{pad}{v} {op} {self.expr(ty)}"]
        if kind == "if" and d > 0:
            return ([f"{pad}if {self.cond(2)} {{"] + self.block(ret, r.randint(1, 2), d - 1, pad + "  ") + [f"{pad}}} else {{"]
                    + self.block(ret, r.randint(0, 2), d - 1, pad + "  ") + [f"{pad}}}"])
        if kind == "match" and d > 0:
            out = [f"{pad}match {self.num('int', 2)} {{"]
            for p in ["0", "1, 2", "-1", "else"]:
                out += [f"{pad}  {p} {{"] + self.block(ret, 1, d - 1, pad + "    ") + [f"{pad}  }}"]
            return out + [f"{pad}}}"]
        if kind == "early":
            return [f"{pad}if {self.cond(2)} {{", f"{pad}  return {self.expr(ret, 2)}", f"{pad}}}"]
        if kind == "guard":
            c = self.cond(1)
            return r.choice([[f"{pad}if {c} and not {c} {{", f'{pad}  throw "no"', f"{pad}}}"],
                             [f"{pad}assert({c} or not {c})"], [f"{pad}assert({c})"]])
        if kind == "loop":
            s, i, step, times = self.fresh("s"), self.fresh("i"), r.randint(1, 5), r.randint(0, 9)
            said = step + (r.random() < 0.2)
            jump = [f"{pad}  if {i} == {r.randint(0, 9)} {{", f"{pad}    {r.choice(['break', 'continue'])}", f"{pad}  }}"]
            self.env.append((s, "int", False))
            return ([f"{pad}var {s} = 0", f"{pad}for {i} in 0..{times}", f"{pad}  invariant {{ {s} == {i} * {said} }}", f"{pad}{{"]
                    + (jump if r.random() < 0.3 else []) + [f"{pad}  {s} += {step}", f"{pad}}}"])
        if kind == "while":
            j, step, top = self.fresh("j"), r.randint(1, 3), r.randint(0, 12)
            low = r.choice([0, 0, -1, -2])
            self.env.append((j, "int", False))
            return [f"{pad}var {j} = {top}", f"{pad}while {j} > 0", f"{pad}  invariant {{ {j} >= {low} and {j} <= {top} }}",
                    f"{pad}  decreases {{ {j} + {r.choice([0, 2, 3])} }}", f"{pad}{{", f"{pad}  {j} -= {step}", f"{pad}}}"]
        return []


class Fn:
    def __init__(self, r, name, helpers):
        self.name = name
        self.params = [(p, r.choice(["int", "int", "int", "u8", "i8", "u16", "i32", "u32", "bool"])) for p in "abc"[:r.randint(1, 3)]]
        self.ret = r.choice(["int", "int", "int", "u8", "i8", "u16", "i32", "bool"])
        self.within = {}  # param -> (low, high), its requires
        for p, t in self.params:
            if t != "bool" and r.random() < 0.3:
                self.within[p] = tuple(sorted((value(r, t), value(r, t))))
        b = Body(r, self.params, helpers)
        self.body = b.block(self.ret, r.randint(0, 3), 2, "  ")
        self.body.append(f"  return {b.expr(self.ret)}")
        self.ensures = []

    def args(self, r):
        return [r.randint(*self.within[p]) if p in self.within and r.random() < 0.7 else
                min(max(value(r, t), self.within[p][0]), self.within[p][1]) if p in self.within else value(r, t)
                for p, t in self.params]

    def call(self, args):
        return f"{self.name}({', '.join(say(a) for a in args)})"

    def text(self):
        head = f"fn {self.name}({', '.join(f'{p}: {t}' for p, t in self.params)}) -> {self.ret}"
        vows = [f"  requires {{ {p} >= {say(lo)} and {p} <= {say(hi)} }}" for p, (lo, hi) in self.within.items()]
        vows += [f"  ensures {{ {e} }}" for e in self.ensures]
        return "\n".join(([head] + vows + ["{"] if vows else [head + " {"]) + self.body + ["}"])

    def promise(self, r, seen):
        """A contract that held on every run so far, or one step past it."""
        if not seen:
            return ["true"]
        results = [out for _, out in seen]
        if self.ret == "bool":
            same = [f"result == {say(results[0])}"] if len(set(results)) == 1 else []
            return [r.choice(same + ["result or not result", "not result or result", f"result == {say(results[0])}"])]
        said = []
        low, high = min(results), max(results)
        off = r.random() < 0.2
        said.append(f"result >= {say(low + 1 if off and low < SIZES[self.ret][1] else low)}")
        said.append(f"result <= {say(high)}")
        for i, (p, t) in enumerate(self.params):
            if t == self.ret:
                for op, holds in (("<=", lambda x, y: x <= y), (">=", lambda x, y: x >= y), ("!=", lambda x, y: x != y)):
                    if all(holds(out, args[i]) for args, out in seen):
                        said.append(f"result {op} {p}")
        for k in (2, 4, 8):
            rest = {abs(x) % k * (1 if x >= 0 else -1) for x in results}
            if len(rest) == 1:
                said.append(f"result % {k} == {say(rest.pop())}")
        return r.sample(said, min(len(said), r.randint(1, 2)))


HELPERS = """fn twice(n: int) -> int {
  return n + n
}

fn small(n: u8) -> u8 {
  return n % 16
}

fn near(n: int) -> int
  requires { n >= -100 and n <= 100 }
  ensures { result >= n - 1 and result <= n + 1 }
{
  return n + 1
}

fn size(n: int) -> int
  ensures { result >= 0 }
{
  return abs(n)
}
"""
CALLS = [("twice", ["int"], "int"), ("small", ["u8"], "u8"), ("near", ["int"], "int"), ("size", ["int"], "int")]


class Broken(Exception):
    pass


def plank(*args):
    print("     " + " ".join([args[1] if len(args) > 1 else "run"] + [os.path.basename(a) for a in args[2:] or args[:1]]), flush=True)
    return subprocess.run(args, capture_output=True, text=True, timeout=900)


def program(fns, main):
    return HELPERS + "\n" + "\n\n".join(f.text() for f in fns) + "\n\nfn main() {\n" + "\n".join(main) + '\n  print("done")\n}\n'


def run(binary, path, text):
    open(path, "w").write(text)
    got = plank(binary, "run", path)
    if got.returncode or not got.stdout.endswith("done\n"):
        raise Broken(f"{path} did not run to the end:\n{got.stdout[-3000:]}{got.stderr[-3000:]}")
    return got.stdout.split("\n")[:-2]


def numbers(binary, r, dir, batch, count):
    path = os.path.join(dir, f"n{batch}.pk")
    fns = [Fn(r, f"f{i}", CALLS) for i in range(30)]
    inputs = [[f.args(r) for _ in range(25)] for f in fns]
    calls = [f'  try {{\n    print("{i} {j} \\({f.call(a)})")\n  }} catch _e {{\n  }}'
             for i, f in enumerate(fns) for j, a in enumerate(inputs[i])]
    seen = [[] for _ in fns]
    for line in run(binary, path, program(fns, calls)):
        i, j, out = line.split(" ")
        seen[int(i)].append((inputs[int(i)][int(j)], out == "true" if out in ("true", "false") else int(out)))
    for f, s in zip(fns, seen):
        f.ensures = f.promise(r, s)

    open(path, "w").write(program(fns, []))
    got = plank(binary, "prove", path)
    if got.returncode not in (0, 1) or "Plank bug" in got.stdout + got.stderr:
        raise Broken(f"plank prove {path} fell over:\n{got.stdout}{got.stderr}")
    verdicts = {m[2]: m[1] for m in re.finditer(r"^(ok|FAIL|open|skip) +(\w+)", got.stdout, re.M)}
    named = dict(re.findall(r"^FAIL (f\d+)\n +\1\((.*)\)$", got.stdout, re.M))

    calls = []
    for f in fns:
        if verdicts.get(f.name) == "ok":
            for _ in range(200):
                c = f.call(f.args(r))
                calls.append(f'  try {{\n    let _r = {c}\n  }} catch e {{\n    print("ok, and it broke: {c}: \\(e)")\n  }}')
        elif f.name in named:
            args = named[f.name].replace("-9223372036854775808", "(-9223372036854775807 - 1)")
            c = f"{f.name}({args})"
            calls.append(f'  try {{\n    let _r = {c}\n    print("FAIL, and it held: {c}")\n  }} catch e {{\n'
                         f'    if "{f.name}() requires" in e {{\n      print("FAIL, outside its requires: {c}")\n    }}\n  }}')
    wrong = run(binary, path, program(fns, calls))
    if wrong:
        raise Broken(f"{path}:\n" + "\n".join(wrong[:10]))
    for v in verdicts.values():
        count[v] = count.get(v, 0) + 1


# what may make a list shorter or longer in the middle of being walked, by its own name or another
MOVES = ["", "", "", "if len(xs) > 0 {\n      let _g = xs.pop()\n    }", "if len(ys) > 0 {\n      let _g = ys.pop()\n    }",
         "if len(xs) < 9 {\n      xs.append(7)\n    }", "if len(ys) < 9 {\n      ys.append(7)\n    }", "cut(xs)", "cut(ys)", "let c = fn() => cut(xs)\n    c()", "let box = Box(xs)\n    cut(box.items)",
         "let all = [xs]\n    cut(all[0])", "let two = (ys, 1)\n    cut(two.0)", "for one in [xs] {\n      cut(one)\n    }",
         "idle(xs)", "let zs = keep(ys)\n    cut(zs)", "if let zs = [xs].first() {\n      cut(zs)\n    }"]
LISTS = """struct Box {
  items: [int]
}

fn cut(v: [int]) {
  if len(v) > 0 {
    let _g = v.pop()
  }
}

fn idle(v: [int]) {
  print(len(v))
}

fn keep(v: [int]) -> [int] {
  return v
}
"""


def walker(r, name):
    ys = r.choice(["xs", "xs", "[1, 2, 3]", "xs[..]", "keep(xs)"])
    at = r.choice(["i", "i", "i + k", "i - 1", "i + 1", "len(xs) - 1 - i", "k"])
    of = r.choice(["xs", "ys"])
    move = r.choice(MOVES)
    move = f"    {move}\n" if move else ""
    test = r.choice(["", "", f"{at} < len({of})", f"{at} >= 0 and {at} < len({of})", "len(xs) > 2"])
    use = f"out = out * 31 + {of}[{at}]"
    use = f"    if {test} {{\n      {use}\n    }}" if test else f"    {use}"
    body = move + use if r.random() < 0.6 else use + "\n" + move.rstrip("\n")
    end = r.choice(["len(xs)", "len(ys)", "len(xs) - 1", "3", "k"])
    if r.random() < 0.5:
        loop = f"  for i in 0..{end} {{\n{body}\n  }}"
    else:
        inv = r.choice(["", "\n    invariant { i >= 0 }", f"\n    invariant {{ i >= 0 and i <= len({of}) }}"])
        head = f"  while i < {end}{inv}\n  {{" if inv else f"  while i < {end} {{"  # a brace goes alone only after a clause
        loop = f"  var i = 0\n{head}\n{body}\n    i += 1\n  }}"
    return f"fn {name}(xs: [int], k: int) -> int {{\n  let ys = {ys}\n  var out = len(ys)\n{loop}\n  return out\n}}\n"


def lists(binary, r, dir, batch, count):
    path = os.path.join(dir, f"l{batch}.pk")
    names = [f"w{i}" for i in range(30)]
    main = []
    for name in names:
        for n, k in [(0, 0), (1, 1), (2, -1), (3, 2), (4, 0), (5, 9), (6, -4)]:
            xs = "[" + ", ".join(str(10 + i) for i in range(n)) + "]" if n else "empty()"
            main.append(f'  try {{\n    print("{name} {n} {k} \\({name}({xs}, {k}))")\n  }} catch e {{\n    print("{name} {n} {k} threw \\(e)")\n  }}')
    text = (LISTS + "\nfn empty() -> [int] {\n  let none: [int] = []\n  return none\n}\n\n" + "\n".join(walker(r, n) for n in names)
            + "\nfn main() {\n" + "\n".join(main) + "\n}\n")
    open(path, "w").write(text)
    said = {}
    for how, flags in (("checked", []), ("proved", ["--proved"])):
        exe = os.path.join(dir, f"l{batch}-{how}")
        built = plank(binary, "build", *flags, path, "-o", exe)
        if built.returncode:
            raise Broken(f"plank build {path} {how}:\n{built.stderr}")
        got = plank(exe)
        said[how] = (got.returncode, got.stdout)
        if flags:
            for m in re.finditer(r": (\d+) of (\d+) index checks", built.stderr):
                count["gone"] = count.get("gone", 0) + int(m[1])
                count["indexes"] = count.get("indexes", 0) + int(m[2])
    if said["checked"] != said["proved"]:
        a, b = said["checked"][1].split("\n"), said["proved"][1].split("\n")
        first = next((f"{x!r} with checks, {y!r} without" for x, y in zip(a, b) if x != y), f"{said['checked'][0]} against {said['proved'][0]}")
        raise Broken(f"{path}: --proved changed what it does: {first}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plank")
    ap.add_argument("--batches", type=int, default=4)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    binary, dir, count = os.path.abspath(a.plank), tempfile.mkdtemp(prefix="soundness-"), {}
    for batch in range(a.seed, a.seed + a.batches):
        try:
            numbers(binary, random.Random(batch), dir, batch, count)
            lists(binary, random.Random(-batch), dir, batch, count)
        except Broken as e:
            sys.exit(f"FAIL seed {batch}: {e}")
        print(f"ok   seed {batch}", flush=True)
    print(f"ok   {count.get('ok', 0)} proofs held, {count.get('FAIL', 0)} breaks were real, {count.get('open', 0)} left open, "
          f"{count.get('skip', 0)} skipped; {count.get('gone', 0)} of {count.get('indexes', 0)} index checks left out changed nothing")


if __name__ == "__main__":
    main()
