#!/bin/sh
# tools/release.sh "title" "notes": test, tag, GitHub release, Homebrew formula, landing. One command per version.
# The version comes from plank.py. Commit everything first; a red suite releases nothing.
set -e
cd "$(dirname "$0")/.."
v=$(./plank --version | awk '{print $2}')
title="${1:?usage: tools/release.sh \"title\" \"notes\"}"
notes="${2:?usage: tools/release.sh \"title\" \"notes\"}"

python3 tools/gen-embed.py >/dev/null
python3 tools/gen-demo.py >/dev/null
if ! python3 test.py >/tmp/plank-test.log; then
    grep -v '^ok' /tmp/plank-test.log
    echo "tests failed, nothing released"
    exit 1
fi
if ! git diff --quiet || ! git diff --cached --quiet; then
    echo "uncommitted changes, commit first"
    exit 1
fi

# the plank people install, built the way Homebrew will build it
pack=$(tools/pack.sh)
try=$(mktemp -d)
plank=$try/plank
tar -xzf "$pack" -C "$try" --strip-components 1
make -C "$try" >/dev/null
if ! python3 test.py "$try/plank" >/tmp/plank-native-test.log; then
    grep -v '^ok' /tmp/plank-native-test.log
    echo "the native plank failed, nothing released"
    exit 1
fi
python3 tools/compat.py "$try/plank"  # old code still runs
python3 tools/soundness.py "$try/plank"  # and nothing it calls proved breaks

# the VS Code extension, packed from the locked versions CI tested
vsix=.dist/plank-vscode-$v.vsix
(cd editors/vscode && npm ci --no-audit --no-fund >/dev/null && npm run package >/dev/null)
mv editors/vscode/plank.vsix "$vsix"

git tag "v$v"
git push -q origin HEAD "v$v"
gh release create "v$v" "$pack" "$vsix" --title "$title" --notes "$notes" >/dev/null

# the tap: a formula for this tarball, once the one GitHub serves is the one that was tested
url="https://github.com/nulljosh/plank/releases/download/v$v/plank-$v.tar.gz"
for try in 1 2 3 4 5 6; do
    curl -sfL "$url" -o "$pack.back" && cmp -s "$pack" "$pack.back" && break
    sleep 5
done
cmp "$pack" "$pack.back" || { echo "GitHub does not serve the tarball that was tested; the formula is unchanged"; exit 1; }
tap=../homebrew-tap
[ -d "$tap" ] || git clone -q https://github.com/nulljosh/homebrew-tap "$tap"
git -C "$tap" pull -q --rebase  # other projects release through the same tap
tools/formula.sh "$url" "$pack" >"$tap/Formula/plank-lang.rb"
git -C "$tap" commit -qam "plank $v" && git -C "$tap" push -q

python3 tools/gen-book.py --pdf >/dev/null
PLANK="$plank" python3 tools/gen-live.py >/dev/null
npx wrangler deploy 2>&1 | grep -E "Deployed|rror"
echo "released $v"
