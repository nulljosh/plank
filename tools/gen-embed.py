"""Copy the C runtime, the types written in Plank, the help text and the `plank doc` table out of plank.py into compiler/embed.pk, so the native compiler
carries them. plank.py stays the one place they are edited. `--check` fails if embed.pk is stale."""
import ast, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
src = open("plank.py").read()
raw = lambda name: re.search(r'^ *%s = r"""(.*?)"""' % name, src, re.S | re.M).group(1)
cooked = lambda name: re.search(r'^ *%s = """(.*?)"""' % name, src, re.S | re.M).group(1).replace('\\"', '"').replace("\\\\", "\\")
out = ["# Made by tools/gen-embed.py from plank.py. Do not edit."]
quoted = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\t", "\\t") + '"'
tree = ast.parse(src)
docs = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "DOCS")
for name, text in (("help_text", ast.get_docstring(tree).strip()), ("runtime_c", raw("RUNTIME")), ("json_src", cooked("JSON_SRC")), ("set_src", cooked("SET_SRC")), ("result_src", cooked("RESULT_SRC")), ("task_src", cooked("TASK_SRC"))):
    lines = ["    " + quoted(l) for l in text.split("\n")]
    out.append(f"fn {name}() -> str {{\n  return [\n" + ",\n".join(lines) + ',\n  ].join("\\n")\n}\n')
rows = ",\n".join(f"    [{quoted(n)}, {quoted(sig)}, {quoted(what)}]" for n, (sig, what) in sorted(docs.items()))
out.append(f"# name, signature, what it does\nfn docs_table() -> [[str]] {{\n  return [\n{rows},\n  ]\n}}\n")
version = re.search(r'^VERSION = "(.*?)"', src, re.M).group(1)
out.append(f'fn version() -> str {{\n  return "{version}"\n}}\n')
text = out[0] + "\n" + "\n".join(out[1:])
path = "compiler/embed.pk"
if "--check" in sys.argv:
    sys.exit(0 if os.path.exists(path) and open(path).read() == text else "compiler/embed.pk is stale: run python3 tools/gen-embed.py")
open(path, "w").write(text)
print(path, len(text), "bytes")
