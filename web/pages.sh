#!/bin/sh
# Puts dist/ on GitHub Pages: sh web/build.sh && sh web/pages.sh
# The gh-pages branch holds only the finished game, one commit, no history.
set -eu
cd "$(dirname "$0")/.."
[ -f dist/wyoming.wasm ] || { echo "first: sh web/build.sh" >&2; exit 1; }
to=$(git remote get-url origin)
from=$(git rev-parse --short HEAD)
name=$(git config user.name) mail=$(git config user.email)
tmp=$(mktemp -d) && trap 'rm -rf "$tmp"' EXIT
cp -R dist/. "$tmp" && touch "$tmp/.nojekyll"
cd "$tmp"
git init -q -b gh-pages
git add -A
git -c user.name="$name" -c user.email="$mail" commit -qm "the game in a browser, from $from"
git push -f "$to" gh-pages
