#!/bin/bash
# build and push the browser version to the gh-pages branch
set -e; cd "$(dirname "$0")/.."; npx vite build >/dev/null; T=$(mktemp -d); cp -R dist/. "$T/"; find "$T" -name '._*' -delete; touch "$T/.nojekyll"; N=$(git config user.name); M=$(git config user.email); U=$(git remote get-url origin); cd "$T"; git init -q -b gh-pages; git config user.name "$N"; git config user.email "$M"; git add -A; git commit -q -m "${1:-Browser build}"; git push -q -f "$U" gh-pages; echo published
