# Lernfeed

Lernen in kurzen Häppchen statt Scrollen auf Social Media. Ein vertikaler Feed wie bei Reels, aber jede Karte ist Klausurstoff: aufdecken, ankreuzen, eine Zahl ausrechnen oder an einer Simulation drehen. Nach einer Runde (15 Karten, etwa 5 Minuten) ist Schluss.

Erstes Fach: **Technische Thermodynamik I** (Prof. Stephan, TU Darmstadt, Klausur 19.03.2027), 158 Karten zu Kap. 1 bis 7.1.

Online: https://eddiwidere.github.io/lernfeed/

## Auf iPhone und Mac nutzen

- **iPhone:** Seite in Safari öffnen → Teilen → „Zum Home-Bildschirm“. Die App läuft dann im Vollbild und offline.
- **Mac:** Seite in Safari öffnen → Ablage → „Zum Dock hinzufügen“.
- **Statt Instagram:** Kurzbefehle → Automation → App → Instagram/TikTok → „Wird geöffnet“ → Aktion „URL öffnen“ mit der Adresse oben.

Der Lernstand liegt nur auf dem Gerät. Unter „Ich“ lässt er sich als Datei sichern und wiederherstellen.

## Aufbau

| Teil | Wo | Was |
| --- | --- | --- |
| Inhalte | `content/src/ttd1.py` → `content/ttd-1/*.json` | Karten und Formeln. Zahlen werden in Python berechnet und gegen die Musterlösungen geprüft. |
| Web-App | `src/` (Svelte 5, Vite, PWA) | Feed, Kurs, Labor, Ich, Formelsammlung |
| Wiederholung | `src/lib/scheduler.ts` | FSRS (ts-fsrs), kein Intervall reicht über den Klausurtermin, in den letzten 10 Tagen jede Karte mindestens einmal |
| Rundenaufbau | `src/lib/session.ts` | fällige Wiederholungen (max. 60 %), neue Karten (max. 5, bei großem Rückstand bis 10), Füller aus Schwächen |
| Simulationen | `public/labor/ttd-labor.html` | TTD-Labor (9 Modi), Kopie aus dem Studienordner |
| Abbildungen | `public/figs/` | aus `figs.py` der TTD-Zusammenfassung |
| iOS/macOS | `ios/` | native SwiftUI-Version mit denselben Inhalten (siehe `ios/README.md`) |
| Android | `android/` | Capacitor-Hülle um die Web-App |

## Entwickeln

```bash
npm install
python3 content/src/build.py     # Karten-JSON neu erzeugen und prüfen
node tools/check-content.mjs     # alle Formeln mit KaTeX prüfen
npm run dev                      # http://localhost:5173
npm run build                    # nach dist/
```

Einzelne Karten ansehen: `http://localhost:5173/#karte=ttd1-k3-feder,ttd1-k5-gt_t2`

TTD-Labor aktualisieren, wenn sich die Simulation im Studienordner ändert:

```bash
tools/sync-labor.sh "/Pfad/zu/Technische Thermodynamik I/Simulationen/ttd-labor.html"
```

### Kartenformat

Jede Karte hat `id`, `type`, `chapter`, `prompt` und je nach Typ:

| Typ | Felder |
| --- | --- |
| `explain` | `title`, optional `img` |
| `flash` | `answer`, optional `explain` |
| `mc`, `formula`, `diagram` | `options`, `correct` (Index), `explain` |
| `sim` | wie `mc`, dazu `sim.mode` (Modus im TTD-Labor) |
| `numeric` | `given`, `value`, `unit` (TeX), `tol` (relativ), `explain`, optional `hint` |

Formeln stehen in `$...$` (inline) oder `$$...$$` (abgesetzt). Der Lernstand hängt an der `id`: eine Karte korrigieren, ohne die ID zu ändern, behält den Fortschritt.

## Veröffentlichen

Jeder Push auf `main` baut die Seite mit GitHub Actions und veröffentlicht sie auf GitHub Pages. Einmalig nötig: Settings → Pages → Source: **GitHub Actions**.

## Native Apps

- **iPhone, iPad, Mac:** SwiftUI-App in `ios/`, Anleitung für Xcode, TestFlight und App Store in [`ios/README.md`](ios/README.md). Jeder Push prüft mit GitHub Actions (macOS), dass sie kompiliert und im iPhone-Simulator startet.
- **Android:** Jeder Push baut eine Test-APK (Actions → „Android-APK bauen“ → Artifacts → `lernfeed-debug-apk`). Auf dem Handy installieren: APK öffnen und „Unbekannte Apps installieren“ erlauben. Lokal: `npm run android` öffnet das Projekt in Android Studio (Node ab 24). Für den Play Store: in Android Studio *Build → Generate Signed App Bundle*, einmalig 25 $ Entwicklergebühr.

Der Lernstand-Export ist in Web, iOS und Android dasselbe JSON-Format und lässt sich zwischen ihnen mitnehmen.
