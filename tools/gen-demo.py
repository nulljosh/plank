"""Write site/demo.js from the real examples, source and output, and the files they import.
The landing page demo never shows anything the compiler did not produce."""
import glob, json, os, subprocess, sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
order = ["hello", "fib", "fizzbuzz", "primes", "sqrt", "strings", "text", "lists", "structs", "dicts", "enums", "optionals", "closures", "textkit", "world", "errors", "contracts", "scripting", "generics", "containers", "collections", "tuples", "interop", "files", "equality", "modules", "sets", "dates", "results", "packages", "loops"]
examples = []
for name in order:
    src = open(f"examples/{name}.pk").read()
    out = open(f"examples/{name}.out").read()
    examples.append({"name": name, "src": src, "out": out})
# the apps: real programs, shown on the landing with their real output
apps = []
for name in ["agent", "calc", "todo", "wordfreq", "ledger", "maze", "life"]:
    src = open(f"apps/{name}.pk").read()
    apps.append({"name": name, "about": src.split("\n")[0].lstrip("# "), "out": open(f"apps/{name}.out").read()})
files = [[p[len("examples/"):], open(p).read()] for p in sorted(glob.glob("examples/lib/*.pk"))]  # what they import
version = subprocess.run(["./plank", "--version"], capture_output=True, text=True).stdout.split()[-1]
js = "window.PLANK_DEMO = " + json.dumps({"version": version, "examples": examples, "apps": apps, "files": files}, ensure_ascii=False) + ";\n"
made = {"site/demo.js": js}
for path, text in made.items():
    if "--check" in sys.argv:
        if not os.path.exists(path) or open(path).read() != text:
            sys.exit(f"{path} is stale, run tools/gen-demo.py")
    else:
        open(path, "w").write(text)
        print(path, len(text), "bytes")
