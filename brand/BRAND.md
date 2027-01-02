# Plank brand kit and design system

Three planks, stacked: red, yellow and green on navy.

## The mark
Three planks on a navy tile, seen from the corner. No text, no outline.

- `../site/icon.svg` is the source of truth: the README, the landing nav and the favicon all use it.
- `icon-1024.png` is the full square at 1024, no alpha. Round it with the page, not in the file.
- `mark.svg` is the three planks alone in `currentColor` for your own background.
- Clear space equal to one plank's thickness. Smallest size 16 px.

## Colour
| Role | Light | Dark |
|---|---|---|
| Accent, links, focus | `#c2361f` red | `#ff8a66` |
| Text on the accent | `#ffffff` | `#2b0d05` |
| Background | `#ffffff` | `#0f1012` |
| Card | `#f3f4f6` | `#191b1f` |
| Wide tiles | `#e6edf8` | `#16233f` |
| Text | `#16181d` | `#f1f2f4` |
| Second text | `#565b66` | `#a3a8b3` |
| Lines | `#e3e5e9` | `#2a2d33` |
| Hero, terminals | `#06254a` navy | same |
| Words on navy | `#ffd633` | same |
| Icon | `#ff6a3d`, `#ffdc00`, `#2ecc40` on `#0b2a4a` to `#001f3f` | same |

White and cool greys, navy, and the three planks. Red is the one that acts: links, buttons, focus. Never purple, never a beige page.

## Art
One picture: the icon's planks, lettered with one program as Plank, as LLVM IR and as machine code. `../tools/hero-art.py` draws it as `site/art/planks.svg`. It opens the landing and the book, and nothing else competes with it.

## Type
System sans only, nothing to download. Code is SF Mono, then Menlo.

## Space and shape
- Space on the 8 point grid. Controls are 48 point capsules. Focus is a ring at 30 percent accent.
- Motion is 0.2 s ease and honours reduced motion.
