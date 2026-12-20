#!/bin/sh
# tools/pack.sh: .dist/plank-VERSION.tar.gz, the Plank people install. It holds the compiler, written in Plank and
# already compiled to LLVM IR (the same on every 64-bit machine), and its C runtime. clang makes a binary of the two, so
# building it needs no Plank, no Python and no network.
set -e
cd "$(dirname "$0")/.."
v=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' plank.py)
dir=.dist/plank-$v
rm -rf "$dir" "$dir.tar.gz"
mkdir -p "$dir/compiler"
stage=$(mktemp -d)
./plank build compiler/plank.pk -o "$stage/one" >/dev/null           # Python builds the compiler,
"$stage/one" build compiler/plank.pk -o "$stage/two" >/dev/null      # that builds itself,
"$stage/two" emit compiler/plank.pk >"$dir/plank.ll"                 # and the copy writes the IR that ships
"$stage/one" emit compiler/plank.pk | cmp - "$dir/plank.ll"
rm -r "$stage"
python3 - "$dir/runtime.c" <<'PY'
import re, sys
open(sys.argv[1], "w").write(re.search(r'^RUNTIME = r"""(.*?)"""', open("plank.py").read(), re.S | re.M).group(1))
PY
cp compiler/*.pk "$dir/compiler/"
cp LICENSE "$dir/"
cat >"$dir/Makefile" <<'MAKE'
# make, then make install. Needs clang 15 or newer, which Plank also uses to build your programs.
PREFIX ?= /usr/local
plank: plank.ll runtime.c
	clang -O2 -w -pthread -DPK_ALONE plank.ll runtime.c -o plank -lm
install: plank
	mkdir -p $(DESTDIR)$(PREFIX)/bin
	cp plank $(DESTDIR)$(PREFIX)/bin/plank
MAKE
tar -czf "$dir.tar.gz" -C .dist "plank-$v"
echo "$dir.tar.gz"
