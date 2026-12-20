# Plank for VS Code

[Plank](https://plank.jaybulb.com) is a small compiled language, written in itself. This adds:

- every mistake in the file, as you type, under the word it is about
- what a name is when you point at it, and a jump to where it comes from
- what could come next, with the fields and methods of whatever is left of the dot
- the outline, `plank fmt` when you save, and a Run button

It needs Plank 7 or newer: `brew install nulljosh/tap/plank-lang`. If `plank` is somewhere VS Code does not look, set `plank.path`.
