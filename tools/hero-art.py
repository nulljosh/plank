"""The hero art: the icon's three planks, each lettered with one stage of the same program. Writes site/art/planks.svg.
The letters are real: `plank emit` and `otool -t` on a main that is only print("Hello"), on an arm64 Mac. 94001b56 is the call to puts."""
import html

PLANKS = [  # id, end label, lettering, top, end and side colours (site/icon.svg), y of the left corner
    ("native", "arm64", "f0000020 9112e000 94001b56", "#2ecc40", "#1f9e31", "#25b536", 750),
    ("ir", "LLVM IR", "call i32 (ptr, ...) @printf", "#ffdc00", "#d9a400", "#f0bd00", 566),
    ("source", "Plank", 'print("Hello")', "#ff6a3d", "#c93a2a", "#e8472f", 382),
]
H = 96
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="160 70 704 890" width="704" height="890" stroke-linejoin="round" stroke-width="14">']
for name, label, text, top, end, side, y in PLANKS:
    size = 44 if name == "source" else 33
    out.append(f'<g id="{name}"><path fill="{top}" stroke="{top}" d="M174 {y}l516-298 160 92-516 298z"/>'
               f'<path fill="{end}" stroke="{end}" d="M174 {y}l160 92v{H}l-160-92z"/>'
               f'<path fill="{side}" stroke="{side}" d="M334 {y + 92}l516-298v{H}l-516 298z"/>'
               f'<g fill="#001f3f" stroke="none" font-family="ui-monospace, SF Mono, Menlo, Consolas, monospace" font-weight="600"><text transform="matrix(.867 .498 0 1 174 {y})" x="92" y="57" font-size="26" text-anchor="middle">{label}</text>'
               f'<text transform="matrix(.866 -.5 0 1 334 {y + 92})" x="28" y="{H / 2 + size * .34:.0f}" font-size="{size}">{html.escape(text, quote=False)}</text></g></g>')
open("site/art/planks.svg", "w").write("\n".join(out) + "\n</svg>\n")
