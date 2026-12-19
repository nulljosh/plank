# Plank brand kit and design system

One plank of wood, seen from the corner, rings on the cut end.

## The mark
A cream plank on an ink tile. No text, no outline, no gradient.

- `../site/icon.svg` is the source of truth: the README, the landing nav and the favicon all use it.
- `icon-1024.png` is the full square at 1024, no alpha. Round it with the page, not in the file.
- `mark.svg` is the plank alone in `currentColor` for your own background.
- Clear space equal to the plank's end grain. Smallest size 16 px.

## Colour
| Role | Light | Dark |
|---|---|---|
| Accent, links, focus | `#85480f` brown | `#d6924c` |
| Text on the accent | `#ffffff` | `#1f1004` |
| Background | `#ffffff` | `#0f1012` |
| Card | `#f3f4f6` | `#191b1f` |
| Wide tiles | `#e6edf8` | `#16233f` |
| Text | `#16181d` | `#f1f2f4` |
| Second text | `#565b66` | `#a3a8b3` |
| Lines | `#e3e5e9` | `#2a2d33` |
| Hero sky, terminals | `#0c1f47` navy | same |
| Plank orange on navy | `#ffb48a` | same |
| Icon | `#f3efe4` plank on `#1c1a17` ink | same |

White and cool greys, navy from the print, and brown as the one colour Plank owns: the orange of clrs.cc taken down to wood, hue 29, so it never drifts to red or burgundy. Never purple or teal, never a beige page.

## Art
One picture: Hokusai's sawyers, *In the Mountains of Totomi Province*, about 1830 (The Met, CC0). `../tools/hero-art.py` cuts it from the museum file. It opens the landing and the book, and nothing else competes with it.

## Type
System sans only, nothing to download. Code is SF Mono, then Menlo.

## Space and shape
- Space on the 8 point grid. Controls are 48 point capsules. Focus is a ring at 30 percent accent.
- Motion is 0.2 s ease and honours reduced motion.
