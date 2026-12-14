import SwiftUI

/// Kursübersicht: Nachholplan, Schwächen, Kapitel mit Fortschritt. Wie src/components/Kurs.svelte.
struct KursView: View {
    @Environment(AppState.self) private var app
    @Binding var tab: Int

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text(app.course?.title ?? "Kurs").font(.system(size: 26, weight: .bold)).foregroundStyle(Theme.ink)
                plan
                let weak = app.weakCards(limit: 5)
                if !weak.isEmpty {
                    Panel {
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Schwächen").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                            ForEach(weak) { c in
                                HStack(alignment: .top) {
                                    Chip(text: "Kap. " + c.chapter.dropFirst())
                                    Text(plain(c.prompt)).font(.system(size: 14)).foregroundStyle(Theme.ink2).lineLimit(2)
                                }
                            }
                        }
                    }
                }
                Text("Kapitel").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                ForEach(app.course?.chapters.sorted(by: { $0.order < $1.order }) ?? []) { ch in
                    chapterRow(ch)
                }
            }
            .padding(20)
            .frame(maxWidth: 620)
            .frame(maxWidth: .infinity)
        }
        .background(Theme.bg.ignoresSafeArea())
    }

    /// Wie viele neue Karten pro Tag bis 14 Tage vor der Klausur, damit alles einmal gesehen ist.
    private var plan: some View {
        let s = app.stats()
        let left = s.total - s.seen
        let days = max(1, (app.daysToExam ?? 60) - 14)
        let perDay = Int(ceil(Double(left) / Double(days)))
        let rounds = Int(ceil(Double(perDay) / Double(max(1, app.settings.newPerSession))))
        return Panel {
            VStack(alignment: .leading, spacing: 8) {
                Text("Nachholplan").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                if left == 0 {
                    Text("Alle Karten gesehen. Jetzt nur noch Wiederholungen.").foregroundStyle(Theme.ink)
                } else {
                    Text("\(left) Karten neu. Mit etwa \(perDay) neuen pro Tag (\(rounds) Runde\(rounds == 1 ? "" : "n")) bist du 14 Tage vor der Klausur durch.")
                        .font(.system(size: 15)).foregroundStyle(Theme.ink)
                }
            }
        }
    }

    private func chapterRow(_ ch: Chapter) -> some View {
        let s = app.stats(chapter: ch.id)
        let focus = app.settings.focusChapter == ch.id
        return Button {
            app.settings.focusChapter = focus ? nil : ch.id
            app.save()
            if !focus { tab = 0 }
        } label: {
            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Text(ch.title).font(.system(size: 16, weight: .semibold)).foregroundStyle(Theme.ink)
                        .multilineTextAlignment(.leading)
                    Spacer()
                    if focus { Chip(text: "Fokus", color: Theme.hot, tint: Theme.hot) }
                }
                Text("\(ch.lectures) · \(s.seen)/\(s.total) gesehen · \(s.due) fällig")
                    .font(.system(size: 13)).foregroundStyle(Theme.ink3)
                ProgressBar(parts: [
                    (Double(s.mastered) / Double(max(1, s.total)), Theme.good),
                    (Double(s.seen - s.mastered) / Double(max(1, s.total)), Theme.hot.opacity(0.7)),
                ])
            }
            .padding(14)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(RoundedRectangle(cornerRadius: 16).fill(Theme.card))
            .overlay(RoundedRectangle(cornerRadius: 16).stroke(focus ? Theme.hot : Theme.line))
        }
        .buttonStyle(.plain)
    }

    private func plain(_ s: String) -> String {
        s.replacingOccurrences(of: "**", with: "").replacingOccurrences(of: "$", with: "")
    }
}
