#!/usr/bin/env bash
# Kopiert das TTD-Labor aus dem Studienordner in die App und entfernt den Link zurück zum MaWi Hub.
# Aufruf: tools/sync-labor.sh "/Pfad/zu/Technische Thermodynamik I/Simulationen/ttd-labor.html"
set -euo pipefail
src="${1:?Pfad zu ttd-labor.html angeben}"
dst="$(dirname "$0")/../public/labor/ttd-labor.html"
mkdir -p "$(dirname "$dst")"
# Eingebettet in der App: Kopfzeile ausblenden, schmale Bildschirme ohne seitliches Überlaufen
css='<style id="lernfeed-embed">@media (max-width:980px){.main{grid-template-columns:minmax(0,1fr)!important}}.main>*{min-width:0}canvas{max-width:100%}.wrap{padding:10px 10px 30px!important}.top.glass{display:none!important}html,body{overflow-x:hidden}</style>'
sed -e 's#<a class="back" href="/lernen">← Lernen</a>##' -e "s#</head>#${css}</head>#" "$src" > "$dst"
echo "TTD-Labor aktualisiert: $dst"
