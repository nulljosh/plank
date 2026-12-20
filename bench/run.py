"""Time every program in bench/ and write the results to bench/results.json, which tools/gen-charts.py draws.

    PLANK=path/to/plank python3 bench/run.py            # best of 5, whole process, start to exit

Compiled languages are timed as finished binaries, so compile time is not in the number. C has no dict of its own, so
it sits out the two that count things. A language that is not installed is skipped.
"""
import json, os, platform, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PLANK = os.path.abspath(os.environ.get("PLANK") or os.path.join(ROOT, "plank"))
RUNS = 5
d = tempfile.mkdtemp()


def version(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.split("\n")[0].strip()


def build(name, ext):
    """The command that runs this program, or None when the tool or the file is missing."""
    src, exe = os.path.join(HERE, f"{name}.{ext}"), os.path.join(d, f"{name}-{ext}")
    tool = {"pk": [PLANK, "build", src, "-o", exe], "c": ["cc", "-O2", src, "-o", exe],
            "swift": ["swiftc", "-O", src, "-o", exe]}.get(ext)
    if not os.path.exists(src):
        return None
    if ext in ("py", "rb"):
        run = shutil.which({"py": "python3", "rb": "ruby"}[ext])
        return [run, src] if run else None
    if not shutil.which(tool[0]):
        return None
    subprocess.run(tool, check=True, capture_output=True)
    return [exe]


results = {"machine": f"{platform.system()} {platform.machine()}", "computer": os.environ.get("COMPUTER") or "a computer with " + (version("sysctl", "-n", "machdep.cpu.brand_string") if platform.system() == "Darwin" else platform.processor()), "runs": RUNS,
           "versions": {"Plank": version(PLANK, "--version"), "Python": version("python3", "--version"),
                        "Ruby": version("ruby", "--version"), "Swift": version("swiftc", "--version"), "C": version("cc", "--version")}}
for name in ("fib", "mandel", "count", "words", "sort"):
    times, answers = {}, set()
    for lang, ext in (("C", "c"), ("Plank", "pk"), ("Swift", "swift"), ("Ruby", "rb"), ("Python", "py")):
        cmd = build(name, ext)
        if not cmd:
            continue
        best = None
        for _ in range(RUNS):
            t = time.perf_counter()
            out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
            took = time.perf_counter() - t
            best = took if best is None else min(best, took)
        answers.add(out)
        times[lang] = round(best, 3)
        print(f"{name:6} {lang:7} {best:.3f} s  {out.strip()}")
    if len(answers) != 1:
        sys.exit(f"{name}: the languages disagree: {answers}")
    results[name] = times
open(os.path.join(HERE, "results.json"), "w").write(json.dumps(results, indent=2) + "\n")
