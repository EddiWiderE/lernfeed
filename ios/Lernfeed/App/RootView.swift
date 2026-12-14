import SwiftUI

struct RootView: View {
    @State private var tab = 0
    @State private var simMode: String?
    @State private var showFormulas = false

    var body: some View {
        TabView(selection: $tab) {
            FeedView(simMode: $simMode, showFormulas: $showFormulas)
                .tabItem { Label("Feed", systemImage: "rectangle.stack") }.tag(0)
            KursView(tab: $tab)
                .tabItem { Label("Kurs", systemImage: "book") }.tag(1)
            LaborView(simMode: $simMode)
                .tabItem { Label("Labor", systemImage: "flask") }.tag(2)
            IchView()
                .tabItem { Label("Ich", systemImage: "person.crop.circle") }.tag(3)
        }
        .tint(Theme.hot)
        .sheet(item: Binding(get: { simMode.map(SimID.init) }, set: { simMode = $0?.id })) { s in
            SimSheet(mode: s.id)
        }
        .sheet(isPresented: $showFormulas) { FormulasView() }
        .onAppear {
            // Für Screenshots im CI: -tab 1 öffnet direkt den Kurs-Tab usw.
            let a = ProcessInfo.processInfo.arguments
            if let i = a.firstIndex(of: "-tab"), i + 1 < a.count, let t = Int(a[i + 1]) { tab = t }
            if let i = a.firstIndex(of: "-sim"), i + 1 < a.count { simMode = a[i + 1] }
        }
    }
}

private struct SimID: Identifiable { let id: String }
