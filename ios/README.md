# Lernfeed für iPhone, iPad und Mac (SwiftUI)

Native Version der Web-App mit denselben Inhalten (`content/`), derselben Planung (FSRS, Deckel am Klausurtermin) und denselben Simulationen (TTD-Labor). Formeln werden wie im Web mit KaTeX gesetzt.

## Einmal einrichten (Mac)

1. Xcode aus dem App Store installieren (ab Version 15) und einmal öffnen.
2. Im Terminal:
   ```sh
   brew install xcodegen node python
   pip3 install pillow
   git clone https://github.com/EddiWiderE/lernfeed.git && cd lernfeed
   npm ci
   python3 content/src/build.py
   ./tools/sync-ios.sh
   cd ios && xcodegen && open Lernfeed.xcodeproj
   ```
3. Nach jeder Inhaltsänderung erneut `python3 content/src/build.py && ./tools/sync-ios.sh` ausführen.

## Testen

- **Auf dem Mac mit iPhone-Ansicht:** Oben in Xcode als Ziel einen Simulator wählen (z. B. „iPhone 16“), dann ⌘R.
- **Direkt auf dem Mac (Apple Silicon):** Ziel „My Mac (Designed for iPhone)“ wählen, ⌘R.
- **Auf dem eigenen iPhone ohne Bezahl-Account:** iPhone per Kabel anschließen, in Xcode unter *Signing & Capabilities* das eigene Apple-ID-Team wählen, Ziel = dein iPhone, ⌘R. Auf dem iPhone unter *Einstellungen → Allgemein → VPN & Geräteverwaltung* dem Entwickler vertrauen. (Läuft mit kostenloser Apple-ID 7 Tage, dann neu installieren.)

## TestFlight und App Store (mit Developer-Account, 99 €/Jahr)

1. In Xcode unter *Signing & Capabilities* dein bezahltes Team wählen. Falls die Bundle-ID `de.eddiwider.lernfeed` vergeben ist, in `project.yml` ändern und `xcodegen` erneut ausführen.
2. Auf [App Store Connect](https://appstoreconnect.apple.com) unter *Apps → +* eine neue App mit dieser Bundle-ID anlegen.
3. In Xcode Ziel „Any iOS Device (arm64)“ wählen, dann *Product → Archive*. Im Organizer *Distribute App → App Store Connect → Upload*.
4. Nach ein paar Minuten erscheint der Build in App Store Connect unter *TestFlight*. Dich selbst als internen Tester eintragen, TestFlight-App auf dem iPhone installieren.
5. Für die Veröffentlichung: Screenshots (Simulator, ⌘S), Beschreibung, Datenschutzangaben („Keine Daten erfasst“) und Kategorie Bildung ausfüllen, Build auswählen, zur Prüfung einreichen.

Vor jedem neuen Upload `CURRENT_PROJECT_VERSION` in `project.yml` erhöhen.

## Aufbau

| Datei | Inhalt |
|---|---|
| `Lernfeed/Model/Models.swift` | Karten, Kapitel, Kurs (gleiches JSON wie die Web-App) |
| `Lernfeed/Model/FSRS.swift` | Planungsalgorithmus FSRS-5 |
| `Lernfeed/Model/AppState.swift` | Lernstand, Fälligkeit, Runden zusammenstellen, Streak |
| `Lernfeed/Views/*` | Feed, Karten, Kurs, Labor, Ich, Formeln |
| `Lernfeed/Web/rich.js` | Text- und Formeldarstellung (KaTeX) |
| `Lernfeed/Resources/` | wird von `tools/sync-ios.sh` erzeugt (nicht im Git) |

Der Lernstand liegt lokal in der App. Über *Ich → Lernstand exportieren* lässt er sich als JSON sichern; das Format ist dasselbe wie in der Web-App.
