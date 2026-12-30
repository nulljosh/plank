"""How well a model writes proved Plank. Each problem in eval/problems.pk goes to `plank write` alone, which asks the
model, proves what comes back and lets it try again up to 4 times. Solved means a proof, not a passing test.

`python3 tools/eval.py PLANK MODEL...`, with the `claude` command signed in. Writes docs/EVAL.md."""

import datetime, os, re, subprocess, sys, tempfile, time

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 3:
    sys.exit(__doc__)
plank, models = os.path.abspath(sys.argv[1]), sys.argv[2:]
text = open(os.path.join(root, "eval/problems.pk")).read()
problems = {m[2]: m[1] for m in re.finditer(r"^(fn (\w+)\(.*?^}\n)", text, re.M | re.S)}

solved = {}
for model in models:
    for name, problem in problems.items():
        dir = tempfile.mkdtemp(prefix="eval-")  # outside any project, so no one's notes reach the model
        open(os.path.join(dir, name + ".pk"), "w").write(problem)
        began = time.time()
        got = subprocess.run([plank, "write", name + ".pk"], cwd=dir, capture_output=True, text=True, timeout=900,
                             env={**os.environ, "PLANK_WRITER": f"claude -p --model {model}"})
        solved[model, name] = got.returncode == 0 and "proved for every input" in got.stdout
        print(f"{model} {name}: {'proved' if solved[model, name] else 'no'} in {time.time() - began:.0f}s", flush=True)
        if not solved[model, name]:
            print((got.stdout + got.stderr).strip()[-600:], flush=True)

rows = ["| problem | " + " | ".join(models) + " |", "| --- |" + " --- |" * len(models)]
rows += [f"| {n} | " + " | ".join("proved" if solved[m, n] else "no" for m in models) + " |" for n in problems]
rows.append("| **total** | " + " | ".join(f"**{sum(solved[m, n] for n in problems)} of {len(problems)}**" for m in models) + " |")
open(os.path.join(root, "docs/EVAL.md"), "w").write(f"""# Can a model write proved Plank?

`plank write` gives a model a contract and a sentence in English, and keeps the answer only if `plank prove` can show
the contract holds for every input. These are the {len(problems)} problems in `eval/problems.pk`, up to 4 tries each, on
{datetime.date.today()}. One run, so read a single row lightly.

""" + "\n".join(rows) + "\n\nRun it: `python3 tools/eval.py plank " + " ".join(models) + "`.\n")
