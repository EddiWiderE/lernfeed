import SwiftUI

/// Durchsuchbare Formelsammlung. Wie src/components/Formulas.svelte.
struct FormulasView: View {
    @Environment(AppState.self) private var app
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""

    private var list: [Formula] {
        let all = app.content.formulasByCourse[app.settings.course] ?? []
        let q = query.lowercased().trimmingCharacters(in: .whitespaces)
        guard !q.isEmpty else { return all }
        return all.filter { $0.title.lowercased().contains(q) || ($0.note ?? "").lowercased().contains(q) || $0.tex.lowercased().contains(q) }
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                LazyVStack(alignment: .leading, spacing: 10) {
                    ForEach(Array(list.enumerated()), id: \.offset) { _, f in
                        VStack(alignment: .leading, spacing: 6) {
                            HStack {
                                Text(f.title).font(.system(size: 14, weight: .semibold)).foregroundStyle(Theme.ink)
                                Spacer()
                                Chip(text: "Kap. " + f.chapter.dropFirst())
                            }
                            RichText(text: "$$\(f.tex)$$", size: 16)
                            if let n = f.note { RichText(text: n, size: 13.5, color: "#a9b0ba") }
                        }
                        .padding(14)
                        .background(RoundedRectangle(cornerRadius: 14).fill(Theme.card))
                        .overlay(RoundedRectangle(cornerRadius: 14).stroke(Theme.line))
                    }
                }
                .padding(16)
            }
            .background(Theme.bg.ignoresSafeArea())
            .searchable(text: $query, prompt: "Formel suchen")
            .navigationTitle("Formeln")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) { Button("Fertig") { dismiss() } }
            }
        }
    }
}
