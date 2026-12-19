"""Draw the book's two charts from real numbers: book/art/collatz.svg from the loop in chapter 3, book/art/bench.svg from
bench/results.json (python3 bench/run.py measures it). Then run tools/gen-book.py.

    python3 tools/gen-charts.py            # --check fails if either drawing is stale
"""
import json, os, sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SANS = 'font-family="-apple-system, Helvetica, Arial, sans-serif"'


def collatz(n=27):
    seen = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        seen.append(n)
    left, right, top, bottom, high = 52, 664, 22, 214, 10000
    x = lambda i: round(left + (right - left) * i / (len(seen) - 1), 1)
    y = lambda v: round(bottom - (bottom - top) * v / high, 1)
    peak = max(seen)
    at = seen.index(peak)
    grid = "".join(f'<path d="M{left} {y(v)}H{right}"/>' for v in (2500, 5000, 7500, 10000))
    ylab = "".join(f'<text x="{left - 8}" y="{y(v) + 4}" text-anchor="end">{v:,}</text>' for v in (0, 5000, 10000))
    xlab = "".join(f'<text x="{x(i)}" y="{bottom + 18}" text-anchor="middle">{i}</text>' for i in (0, 25, 50, 75, 100))
    points = " ".join(f"{x(i)},{y(v)}" for i, v in enumerate(seen))
    return f'''<svg viewBox="0 0 680 254" role="img" aria-label="The value of n at each of the {len(seen) - 1} steps from 27 to 1: it stays low, climbs to {peak} at step {at}, then falls to 1" {SANS} font-size="12">
  <g class="fig-grid">{grid}</g>
  <path d="M{left} {bottom}H{right}" stroke="currentColor" stroke-width="1.5"/>
  <polyline class="draw fig-line" pathLength="1" points="{points}"/>
  <circle class="step fig-dot" style="--i: 4" cx="{x(at)}" cy="{y(peak)}" r="4.5"/>
  <g class="step" style="--i: 4" fill="currentColor"><text x="{x(at) - 12}" y="{y(peak) + 4}" text-anchor="end" font-weight="700">{peak:,} at step {at}</text></g>
  <g fill="currentColor" class="fig-sub">{ylab}{xlab}<text x="{(left + right) / 2}" y="{bottom + 36}" text-anchor="middle">steps</text><text x="{left}" y="12">n</text></g>
</svg>
'''


def bench():
    r = json.load(open("bench/results.json"))
    panels = (("fib", "fib(35): 30 million calls"), ("count", "counting 2 million numbers in a dict"))
    top, out, row = 18, [], 26
    left, right = 70, 600
    most = max(max(r[k].values()) for k, _ in panels)
    for key, title in panels:
        out.append(f'<text x="0" y="{top}" font-weight="700" fill="currentColor">{title}</text>')
        for i, (lang, s) in enumerate(sorted(r[key].items(), key=lambda t: t[1])):
            y = top + 12 + i * row
            w = max(3, round((right - left) * s / most, 1))
            mine = lang == "Plank"
            out.append(f'<text x="{left - 10}" y="{y + 14}" text-anchor="end" fill="currentColor"{" font-weight=" + chr(34) + "700" + chr(34) if mine else ""}>{lang}</text>'
                       f'<path class="{"fig-mine" if mine else "fig-other"}" d="M{left} {y}h{w - 2}q2 0 2 2v14q0 2 -2 2h-{w - 2}z"/>'
                       f'<text x="{left + w + 8}" y="{y + 14}" fill="currentColor" class="fig-sub">{s:.2f} s</text>')
        top += 12 + len(r[key]) * row + 30
    says = "; ".join(f"{title}: " + ", ".join(f"{l} {s:.2f} seconds" for l, s in r[k].items()) for k, title in panels)
    return f'''<svg viewBox="0 0 680 {top - 22}" role="img" aria-label="{says}" {SANS} font-size="13">
  {(chr(10) + "  ").join(out)}
</svg>
'''


stale = []
for path, svg in (("book/art/collatz.svg", collatz()), ("book/art/bench.svg", bench())):
    if "--check" in sys.argv:
        if not os.path.exists(path) or open(path).read() != svg:
            stale.append(path)
    else:
        open(path, "w").write(svg)
        print("wrote", path)
if stale:
    sys.exit(f"{', '.join(stale)} stale, run python3 tools/gen-charts.py")
