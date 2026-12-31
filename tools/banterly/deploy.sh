#!/bin/bash
# Copies the built app (docs/english) to the lumbli.com repository. Voice recordings stay in this repo's Pages site (too big for two sites).
# Use: tools/banterly/deploy.sh /path/to/lumbli-clone
set -e
SRC="$(cd "$(dirname "$0")/../.." && pwd)/docs/english"; D="$1"
mkdir -p "$SRC/course/turn"; cp -u "$SRC"/../../lumbli-audio/*.json "$SRC/course/turn/" 2>/dev/null || true
[ -f "$D/CNAME" ] || { echo "no CNAME in $D: wrong folder?"; exit 1; }
find "$D" -mindepth 1 -maxdepth 1 ! -name .git ! -name CNAME ! -name README.md ! -name privacy.html -exec rm -rf {} +
tar -C "$SRC" --exclude=./audio --exclude=./course/audio -cf - . | tar -C "$D" -xf -
touch "$D/.nojekyll"
cd "$D"; git add -A; git -c user.name="Osama" -c user.email="chamanutrition@gmail.com" commit -q -m "Lumbli $(grep -o 'banterly-v[0-9]*' sw.js | grep -o 'v[0-9]*')" || true
git pull -q --rebase origin main; git push -q origin HEAD:main; git log --oneline -1
