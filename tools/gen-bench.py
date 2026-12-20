"""The benchmark page, site/bench/index.html, from bench/results.json (python3 bench/run.py measures it).

    python3 tools/gen-bench.py             # --check fails if the page is stale
"""
import html, json, os, re, sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = "site/bench/index.html"
r = json.load(open("bench/results.json"))
TESTS = {
    "fib": ("Calling functions", "fib(35), which is 30 million calls and nothing else."),
    "mandel": ("Arithmetic", "490,000 points of the Mandelbrot set, up to 200 steps each."),
    "count": ("A dict of numbers", "Two million numbers counted into 50,000 keys. C has no dict, so it sits this one out."),
    "words": ("Text", "Build a text of 400,000 words, split it, put each in capitals and count it. Also without C."),
    "sort": ("Sorting", "300,000 people by age and then number, with a function that compares two."),
}
EXT = {"C": "c", "Plank": "pk", "Swift": "swift", "Ruby": "rb", "Python": "py"}
SRC = "https://github.com/nulljosh/plank/blob/main/bench/"


def chart(key):
    times = sorted(r[key].items(), key=lambda t: t[1])
    most = times[-1][1]
    rows = "".join(
        f'<li{" class=" + chr(34) + "mine" + chr(34) if lang == "Plank" else ""}><a href="{SRC}{key}.{EXT[lang]}">{lang}</a>'
        f'<i style="--w: {max(.4, s / most * 100):.1f}%"></i><b>{s:.2f}<small> s</small></b></li>' for lang, s in times)
    title, what = TESTS[key]
    code = html.escape(open(f"bench/{key}.pk").read().strip(), quote=False)
    return (f'<section class="race"><h2>{title}</h2><p>{what}</p>\n<ol class="bars">{rows}</ol>\n'
            f'<details><summary>The Plank program</summary><pre>{code}</pre></details></section>')


short = lambda v: re.sub(r"^(Apple |plank |Python |ruby )|( version)|\s*\(.*$|\s*\+PRISM.*$", "", v).strip()
versions = ", ".join(f"{'clang' if lang == 'C' else lang} {re.search(r'[0-9][0-9.]*', short(v)).group(0)}" for lang, v in r["versions"].items())
page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>How fast is Plank? Five programs in five languages.</title>
<meta name="description" content="Plank timed against C, Swift, Ruby and Python on five small programs, with the source of every one.">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0f1012" media="(prefers-color-scheme: dark)">
<meta property="og:title" content="How fast is Plank?">
<meta property="og:image" content="https://plank.jaybulb.com/og.png">
<link rel="canonical" href="https://plank.jaybulb.com/bench/">
<link rel="icon" href="../icon.svg">
<link rel="stylesheet" href="../tokens.css?v=7">
<link rel="stylesheet" href="../landing.css?v=10">
<style>
main {{ max-width: 720px; margin: 0 auto; padding: 128px 20px 72px; }}
h1 {{ font: 600 clamp(34px, 6vw, 48px)/1.08 var(--display); letter-spacing: -.028em; text-align: center; text-wrap: balance; }}
.sub {{ text-wrap: balance; }}
.race {{ padding: 40px 0 8px; }}
.race h2 {{ font-size: 24px; line-height: 30px; text-align: left; }}
.race > p {{ margin-top: 4px; color: var(--sub); font-size: 15px; line-height: 22px; }}
.bars {{ list-style: none; margin: 16px 0 0; padding: 0; }}
.bars li {{ display: grid; grid-template-columns: 64px 1fr; align-items: center; gap: 12px; min-height: 36px; position: relative; padding-right: 64px; }}
.bars a {{ color: var(--text); text-decoration: none; text-align: right; font-size: 15px; padding: 7px 0; }}
.bars a:hover {{ text-decoration: underline; }}
.bars i {{ display: block; height: 18px; width: var(--w); border-radius: 0 4px 4px 0; background: color-mix(in srgb, var(--sub) 42%, var(--bg)); }}
.bars b {{ position: absolute; right: 0; font-weight: 500; font-size: 15px; font-variant-numeric: tabular-nums; color: var(--sub); }}
.bars small {{ font-size: 13px; }}
.bars .mine a, .bars .mine b {{ font-weight: 700; color: var(--accent); }}
.bars .mine i {{ background: var(--accent); }}
.race details {{ margin-top: 8px; }}
.race summary {{ padding: 12px 0; color: var(--accent); font-size: 15px; font-weight: 600; cursor: pointer; }}
.race pre {{ padding: 14px 16px; border-radius: 8px; background: var(--card); font: 13px/20px var(--mono); letter-spacing: 0; overflow-x: auto; }}
.how {{ margin-top: 48px; padding-top: 24px; border-top: 1px solid var(--border); color: var(--sub); font-size: 15px; line-height: 23px; }}
.how p + p {{ margin-top: 12px; }}
</style>
</head>
<body>
<nav class="localnav" aria-label="Plank">
  <div class="pill">
    <a class="brand" href="../" aria-label="Plank, home"><i></i><span>Plank</span></a>
    <a class="link" href="../#programs">Programs</a><a class="link" href="../#language">Language</a><a class="link" href="../book/">Book</a>
    <a class="get" href="../#install">Install</a>
  </div>
</nav>
<main>
<h1>How fast is Plank?</h1>
<p class="sub">Five small programs, written the same way in up to five languages. Shorter is better.</p>
{(chr(10)).join(chart(k) for k in TESTS)}
<div class="how">
<p>Each time is the best of {r["runs"]} runs of the whole program, start to exit, on {r["computer"]}. Plank, C and Swift are timed as finished programs, without the time to compile them.</p>
<p>{versions}.</p>
<p>Small programs do not describe a language, so do not trust a chart you cannot rerun: every program is in <a href="https://github.com/nulljosh/plank/tree/main/bench">the bench folder</a>, and <code>python3 bench/run.py</code> times them on your computer.</p>
</div>
</main>
</body>
</html>
'''
if "--check" in sys.argv:
    sys.exit(0 if os.path.exists(OUT) and open(OUT).read() == page else f"{OUT} is stale: run python3 tools/gen-bench.py")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(page)
print(OUT, len(page), "bytes")
