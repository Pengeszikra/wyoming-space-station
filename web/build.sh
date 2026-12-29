#!/bin/sh
# The browser's version into dist/: sh web/build.sh, then python3 -m http.server -d dist
# Needs Blood 0.0.25, Clang and wasm-ld (macOS: brew install llvm lld).
set -eu
cd "$(dirname "$0")/.."
rm -rf dist && mkdir -p dist/data dist/models/cast
# the page gives the SDL and OpenGL functions, so the linker has to leave them open
ld=$(mktemp) && trap 'rm -f "$ld"' EXIT
printf '#!/bin/sh\nexec "%s" --allow-undefined "$@"\n' "${BLOOD_WASM_LD:-$(command -v wasm-ld)}" > "$ld" && chmod +x "$ld"
BLOOD_WASM_LD=$ld blood build --release --target wasm32-unknown-unknown --emit cdylib -o dist/wyoming.wasm
cp web/index.html web/manifest.webmanifest web/icon.svg web/icon-*.png dist/
cp data/font.sdf data/font-OFL.txt data/deepsky.json data/story.json data/sounds.bank dist/data/
cp models/*.3draft dist/models/
cp models/cast/*.3draft dist/models/cast/
# the service worker knows this build by its contents, and all of its files
files=$(cd dist && find . -type f ! -name '*.txt' | sort | sed 's/^\.\///;s/.*/"&"/' | tr '\n' ',')
build=$(cd dist && find . -type f | sort | xargs cat | cksum | cut -d' ' -f1)
sed "s|@BUILD@|$build|;s|@FILES@|[\"./\",${files%,}]|" web/sw.js > dist/sw.js
du -sh dist
