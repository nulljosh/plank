"""Write what runs Plank in a page: site/live/runtime.wasm, the C runtime, and site/live/compiler.wasm, the compiler.

runtime.wasm is in the repo, since making it takes a C compiler that knows WebAssembly (Zig's, which uv fetches). It is
only made again when the runtime changes; --check says whether it has to be. compiler.wasm is not in the repo: Plank
makes it from itself in seconds, and release.sh does before it deploys, along with ai.pk, a copy of the library. PLANK names the native plank to make it with."""
import hashlib, os, re, shutil, subprocess, sys, tempfile

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
OUT = "site/live/runtime.wasm"
ZIG = "ziglang==0.17.1"
source = re.search(r'^RUNTIME = r"""(.*?)"""', open("plank.py").read(), re.S | re.M).group(1)
FLAGS = ["-target", "wasm32-wasi", "-mexec-model=reactor", "-O2", "-w", "-DPK_ALONE", "-s", "-Wl,--export-dynamic", "-fvisibility=default", "-Wl,--export-table",
         "-Wl,--growable-table", "-Wl,--export=__stack_pointer", "-Wl,-z,stack-size=8388608", "-Wl,--max-memory=1073741824"]
# its last bytes are a section that says what it was made from
mark = b"made from " + hashlib.sha256("\0".join([source, open("tools/live.c").read(), ZIG, *FLAGS]).encode()).hexdigest().encode()

fresh = os.path.exists(OUT) and open(OUT, "rb").read().endswith(mark)
if "--check" in sys.argv:
    sys.exit(0 if fresh else f"{OUT} is stale, run tools/gen-live.py")
if not fresh:
    with tempfile.TemporaryDirectory() as d:
        open(d + "/runtime.c", "w").write(source)
        subprocess.run(["uvx", "--python", "3.12", "--from", ZIG, "python", "-m", "ziglang", "cc", *FLAGS, d + "/runtime.c", "tools/live.c", "-o", d + "/runtime.wasm"], check=True)
        body = open(d + "/runtime.wasm", "rb").read()
    named = bytes([4]) + b"mark" + mark
    open(OUT, "wb").write(body + bytes([0, len(named)]) + named)
    print(OUT, os.path.getsize(OUT), "bytes")
plank = os.path.abspath(os.environ.get("PLANK") or "./plank")
with tempfile.TemporaryDirectory() as d:
    if "PLANK" not in os.environ:  # plank.py does not write WebAssembly, but it can build the one that does
        subprocess.run([plank, "build", "compiler/plank.pk", "-o", d + "/plank"], check=True, stdout=subprocess.DEVNULL)
        plank = d + "/plank"
    subprocess.run([plank, "build", "compiler/plank.pk", "-o", "site/live/compiler.wasm"], check=True, stdout=subprocess.DEVNULL)
shutil.copy("lib/ai.pk", "site/live/ai.pk")  # the one library, for programs that import it
print("site/live/compiler.wasm", os.path.getsize("site/live/compiler.wasm"), "bytes")
