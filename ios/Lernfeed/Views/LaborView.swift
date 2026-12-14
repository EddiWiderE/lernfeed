import SwiftUI

/// Alle Simulationen des TTD-Labors als Kacheln. Wie src/components/Labor.svelte.
struct LaborView: View {
    @Environment(AppState.self) private var app
    @Binding var simMode: String?

    private let cols = [GridItem(.adaptive(minimum: 150), spacing: 12)]

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text("Labor").font(.system(size: 26, weight: .bold)).foregroundStyle(Theme.ink)
                Text("Interaktive Simulationen zu den Kapiteln. Regler bewegen, Zahlen beobachten.")
                    .font(.system(size: 14)).foregroundStyle(Theme.ink2)
                LazyVGrid(columns: cols, spacing: 12) {
                    ForEach(app.course?.labs ?? []) { lab in
                        Button { simMode = lab.id } label: {
                            VStack(alignment: .leading, spacing: 8) {
                                Image(systemName: "waveform.path.ecg").font(.system(size: 20)).foregroundStyle(Theme.cold)
                                Text(lab.name).font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink)
                                    .multilineTextAlignment(.leading)
                                    .lineLimit(2).minimumScaleFactor(0.75)
                                Text(lab.ref).font(.system(size: 12)).foregroundStyle(Theme.ink3)
                            }
                            .padding(14)
                            .frame(maxWidth: .infinity, minHeight: 120, alignment: .topLeading)
                            .background(RoundedRectangle(cornerRadius: 16).fill(Theme.card))
                            .overlay(RoundedRectangle(cornerRadius: 16).stroke(Theme.cold.opacity(0.25)))
                        }
                        .buttonStyle(.plain)
                    }
                }
            }
            .padding(20)
            .frame(maxWidth: 820)
            .frame(maxWidth: .infinity)
        }
        .background(Theme.bg.ignoresSafeArea())
    }
}

/// Blatt mit der Simulation.
struct SimSheet: View {
    @Environment(AppState.self) private var app
    @Environment(\.dismiss) private var dismiss
    let mode: String

    var body: some View {
        NavigationStack {
            LabWebView(file: app.course?.labFile ?? "labor/ttd-labor.html", mode: mode)
                .ignoresSafeArea(edges: .bottom)
                .navigationTitle(app.course?.labs?.first { $0.id == mode }?.name ?? "Simulation")
                .navigationBarTitleDisplayMode(.inline)
                .toolbar {
                    ToolbarItem(placement: .confirmationAction) { Button("Fertig") { dismiss() } }
                }
        }
    }
}
