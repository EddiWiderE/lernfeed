import SwiftUI
import UniformTypeIdentifiers

/// Statistik, Einstellungen, Sicherung. Wie src/components/Ich.svelte.
struct IchView: View {
    @Environment(AppState.self) private var app
    @State private var importing = false
    @State private var confirmReset = false
    @State private var message: String?

    var body: some View {
        @Bindable var app = app
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text("Ich").font(.system(size: 26, weight: .bold)).foregroundStyle(Theme.ink)
                HStack(spacing: 10) {
                    tile("\(app.streak.days)", "Tage in Folge", Theme.hot)
                    tile("\(app.reviewsToday)", "Karten heute", Theme.good)
                    tile(app.daysToExam.map { "\($0)" } ?? "–", "Tage bis Klausur", Theme.warm)
                }
                calendar

                Panel {
                    VStack(alignment: .leading, spacing: 14) {
                        Text("Einstellungen").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                        segment("Karten pro Runde", [10, 15, 20], $app.settings.sessionSize)
                        segment("Neue Karten pro Runde", [3, 5, 8], $app.settings.newPerSession)
                        segment("Runden pro Tag (Ziel)", [1, 3, 5], $app.settings.dailyGoal)
                    }
                }
                .onChange(of: app.settings) { app.save() }

                Panel {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Statt Social Media").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                        Text("Leg Lernfeed dorthin, wo bisher Instagram oder TikTok lag. In Einstellungen → Bildschirmzeit → App-Limits kannst du Social-Media-Apps begrenzen und Lernfeed unter \"Immer erlaubt\" eintragen.")
                            .font(.system(size: 14)).foregroundStyle(Theme.ink2)
                    }
                }

                Panel {
                    VStack(alignment: .leading, spacing: 10) {
                        Text("Sicherung").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                        Text("Der Lernstand liegt nur auf diesem Gerät. Exportiere ihn als Datei, um ihn mitzunehmen (auch in die Web-Version).")
                            .font(.system(size: 14)).foregroundStyle(Theme.ink2)
                        ShareLink(item: exportFile(), preview: SharePreview("Lernfeed-Sicherung")) {
                            Text("Lernstand exportieren")
                        }.buttonStyle(PrimaryButtonStyle(filled: false))
                        Button("Lernstand importieren") { importing = true }
                            .buttonStyle(PrimaryButtonStyle(filled: false))
                        Button("Alles zurücksetzen") { confirmReset = true }
                            .font(.system(size: 14, weight: .semibold)).foregroundStyle(Theme.bad)
                        if let m = message { Text(m).font(.system(size: 13)).foregroundStyle(Theme.ink2) }
                    }
                }
            }
            .padding(20)
            .frame(maxWidth: 620)
            .frame(maxWidth: .infinity)
        }
        .background(Theme.bg.ignoresSafeArea())
        .fileImporter(isPresented: $importing, allowedContentTypes: [.json]) { result in
            guard case .success(let url) = result else { return }
            let access = url.startAccessingSecurityScopedResource()
            defer { if access { url.stopAccessingSecurityScopedResource() } }
            if let d = try? Data(contentsOf: url), app.apply(d) {
                app.save()
                message = "Lernstand importiert."
            } else {
                message = "Die Datei konnte nicht gelesen werden."
            }
        }
        .confirmationDialog("Gesamten Lernstand löschen?", isPresented: $confirmReset, titleVisibility: .visible) {
            Button("Löschen", role: .destructive) { app.reset(); message = "Zurückgesetzt." }
        }
    }

    private func tile(_ v: String, _ l: String, _ c: Color) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(v).font(.system(size: 26, weight: .bold, design: .rounded)).foregroundStyle(c)
            Text(l).font(.system(size: 12)).foregroundStyle(Theme.ink3)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 16).fill(Theme.card))
        .overlay(RoundedRectangle(cornerRadius: 16).stroke(Theme.line))
    }

    /// Die letzten 14 Tage: gefüllt, wenn das Tagesziel erreicht wurde.
    private var calendar: some View {
        let cal = Calendar(identifier: .gregorian)
        let days = (0..<14).reversed().map { cal.date(byAdding: .day, value: -$0, to: Date())! }
        return Panel {
            VStack(alignment: .leading, spacing: 10) {
                Text("Letzte 14 Tage").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                HStack(spacing: 5) {
                    ForEach(days, id: \.self) { d in
                        let n = app.sessionsByDay[AppState.dayKey(d)] ?? 0
                        let goal = max(1, app.settings.dailyGoal)
                        RoundedRectangle(cornerRadius: 5)
                            .fill(n == 0 ? Color.white.opacity(0.06) : Theme.hot.opacity(0.3 + 0.7 * min(1, Double(n) / Double(goal))))
                            .frame(height: 26)
                    }
                }
            }
        }
    }

    private func segment(_ title: String, _ values: [Int], _ value: Binding<Int>) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title).font(.system(size: 14)).foregroundStyle(Theme.ink2)
            Picker(title, selection: value) {
                ForEach(values, id: \.self) { Text("\($0)").tag($0) }
            }
            .pickerStyle(.segmented)
        }
    }

    private func exportFile() -> URL {
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("lernfeed-\(AppState.dayKey()).json")
        try? app.exportData().write(to: url, options: .atomic)
        return url
    }
}
