#!/usr/bin/env bash
# Kopiert Inhalte und Web-Ressourcen in das iOS-Projekt (ios/Lernfeed/Resources).
# Vorher: npm ci (für KaTeX) und python3 content/src/build.py.
set -euo pipefail
cd "$(dirname "$0")/.."
R=ios/Lernfeed/Resources
rm -rf "$R/content" "$R/web"
mkdir -p "$R/content" "$R/web/katex/fonts"
cp content/courses.json "$R/content/"
for d in content/*/; do
  n=$(basename "$d"); [ "$n" = src ] && continue
  mkdir -p "$R/content/$n"; cp "$d"*.json "$R/content/$n/"
done
cp -R public/figs public/labor "$R/web/"
cp ios/Lernfeed/Web/rich.js "$R/web/"
cp node_modules/katex/dist/katex.min.js node_modules/katex/dist/katex.min.css "$R/web/katex/"
cp node_modules/katex/dist/fonts/*.woff2 "$R/web/katex/fonts/"
# App-Icon (1024 px) aus dem Web-Icon
python3 - <<'PY'
from PIL import Image
im = Image.open("public/icon-512.png").convert("RGB").resize((1024, 1024), Image.LANCZOS)
im.save("ios/Lernfeed/Assets.xcassets/AppIcon.appiconset/icon-1024.png")
PY
echo "iOS-Ressourcen aktualisiert: $(find "$R" -type f | wc -l) Dateien"
