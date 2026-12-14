import SwiftUI

/// Der Feed: eine Runde aus Karten, eine nach der anderen, Wischen nach oben oder "Weiter".
/// Gleicher Ablauf wie src/components/Feed.svelte.
struct FeedView: View {
    @Environment(AppState.self) private var app
    @Binding var simMode: String?
    @Binding var showFormulas: Bool

    private struct Item: Identifiable {
        let id = UUID()
        let card: Card
        let review: Bool
        var requeued = false
    }

    @State private var items: [Item] = []
    @State private var pos = 0
    @State private var pending: [UUID: Grade] = [:]
    @State private var running = false
    @State private var finished = false
    @State private var results: [Grade] = []
    @State private var started = Date()
    @State private var drag: CGFloat = 0

    var body: some View {
        ZStack {
            Theme.bg.ignoresSafeArea()
            if finished {
                summary
            } else if running, pos < items.count {
                session
            } else {
                start
            }
        }
        .onAppear {
            // Für Screenshots im CI: -autostart beginnt direkt eine Runde.
            if !running && ProcessInfo.processInfo.arguments.contains("-autostart") { begin(.normal) }
        }
    }

    // MARK: Start

    private var start: some View {
        let s = app.stats()
        let streak = app.streak
        return ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                HStack {
                    Text("Lernfeed").font(.system(size: 30, weight: .bold)).foregroundStyle(Theme.ink)
                    Spacer()
                    Button { showFormulas = true } label: {
                        Image(systemName: "function").font(.system(size: 17, weight: .semibold))
                            .foregroundStyle(Theme.ink2).frame(width: 40, height: 40)
                            .background(Circle().fill(Theme.bg2))
                    }
                }
                if let c = app.course {
                    Text(c.title).font(.system(size: 15)).foregroundStyle(Theme.ink2)
                }
                HStack(spacing: 10) {
                    stat("\(streak.days)", "Tage in Folge", streak.today ? Theme.hot : Theme.ink3)
                    stat("\(s.due)", "fällig", Theme.cold)
                    stat(app.daysToExam.map { "\($0)" } ?? "–", "Tage bis Klausur", Theme.warm)
                }
                Panel {
                    VStack(alignment: .leading, spacing: 10) {
                        Text("Fortschritt").font(.system(size: 13, weight: .semibold)).foregroundStyle(Theme.ink3)
                        ProgressBar(parts: [
                            (Double(s.mastered) / Double(max(1, s.total)), Theme.good),
                            (Double(s.seen - s.mastered) / Double(max(1, s.total)), Theme.hot.opacity(0.7)),
                        ])
                        Text("\(s.seen) von \(s.total) Karten gesehen, \(s.mastered) sitzen")
                            .font(.system(size: 14)).foregroundStyle(Theme.ink2)
                        Text("Heute: \(app.sessionsToday) von \(app.settings.dailyGoal) Runden")
                            .font(.system(size: 14)).foregroundStyle(Theme.ink2)
                    }
                }
                Button { begin(.normal) } label: {
                    Text("Runde starten (\(app.settings.sessionSize) Karten)")
                }.buttonStyle(PrimaryButtonStyle())
                HStack(spacing: 10) {
                    Button { begin(.weak) } label: { Text("Schwächen") }
                        .buttonStyle(PrimaryButtonStyle(filled: false))
                        .disabled(app.weakCards().isEmpty)
                    Button { begin(.new) } label: { Text("Nur Neues") }
                        .buttonStyle(PrimaryButtonStyle(filled: false))
                }
                if let f = app.settings.focusChapter, let ch = app.course?.chapters.first(where: { $0.id == f }) {
                    HStack {
                        Text("Fokus: \(ch.title)").font(.system(size: 14)).foregroundStyle(Theme.ink2)
                        Spacer()
                        Button("Aufheben") { app.settings.focusChapter = nil; app.save() }
                            .font(.system(size: 14, weight: .semibold)).foregroundStyle(Theme.hot)
                    }
                }
                Text("Statt zu scrollen: 15 Karten dauern etwa 5 Minuten.")
                    .font(.system(size: 13)).foregroundStyle(Theme.ink3)
            }
            .padding(20)
            .frame(maxWidth: 620)
            .frame(maxWidth: .infinity)
        }
    }

    private func stat(_ v: String, _ l: String, _ c: Color) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            Text(v).font(.system(size: 26, weight: .bold, design: .rounded)).foregroundStyle(c)
            Text(l).font(.system(size: 12)).foregroundStyle(Theme.ink3)
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 16).fill(Theme.card))
        .overlay(RoundedRectangle(cornerRadius: 16).stroke(Theme.line))
    }

    private func begin(_ mode: AppState.Mode) {
        let cards = app.buildSession(mode: mode)
        guard !cards.isEmpty else { return }
        items = cards.map { Item(card: $0, review: !app.isNew($0.id)) }
        pos = 0
        pending = [:]
        results = []
        started = Date()
        finished = false
        withAnimation { running = true }
    }

    // MARK: Runde

    private var session: some View {
        let item = items[pos]
        let answered = pending[item.id] != nil
        return VStack(spacing: 0) {
            HStack(spacing: 10) {
                Button { endEarly() } label: {
                    Image(systemName: "xmark").font(.system(size: 15, weight: .semibold))
                        .foregroundStyle(Theme.ink2).frame(width: 34, height: 34)
                        .background(Circle().fill(Theme.bg2))
                }
                ProgressBar(parts: [(Double(pos) / Double(max(1, items.count)), Theme.hot)])
                Text("\(pos + 1)/\(items.count)").font(.system(size: 13, design: .monospaced)).foregroundStyle(Theme.ink3)
                Button { showFormulas = true } label: {
                    Image(systemName: "function").font(.system(size: 15, weight: .semibold))
                        .foregroundStyle(Theme.ink2).frame(width: 34, height: 34)
                        .background(Circle().fill(Theme.bg2))
                }
            }
            .padding(.horizontal, 16).padding(.vertical, 8)

            ScrollView {
                CardView(card: item.card, review: item.review, onAnswer: { g in answer(item, g) }, onOpenSim: { simMode = $0 })
                    .id(item.id)
                    .padding(.horizontal, 14).padding(.top, 8).padding(.bottom, 24)
                    .frame(maxWidth: .infinity)
                    .offset(y: min(0, drag))
            }
            .scrollDismissesKeyboard(.interactively)
            .transition(.asymmetric(insertion: .move(edge: .bottom).combined(with: .opacity), removal: .opacity))

            if answered {
                Button { advance() } label: { Label("Weiter", systemImage: "arrow.up") }
                    .buttonStyle(PrimaryButtonStyle())
                    .padding(.horizontal, 16).padding(.bottom, 10)
                    .transition(.move(edge: .bottom).combined(with: .opacity))
            }
        }
        .simultaneousGesture(
            DragGesture(minimumDistance: 30)
                .onChanged { v in if answered && v.translation.height < 0 && abs(v.translation.width) < 60 { drag = v.translation.height / 3 } }
                .onEnded { v in
                    if answered && v.translation.height < -120 && abs(v.translation.width) < 80 { advance() }
                    withAnimation(.spring) { drag = 0 }
                }
        )
        .animation(.easeOut(duration: 0.2), value: answered)
    }

    private func answer(_ item: Item, _ g: Grade) {
        let first = pending[item.id] == nil
        pending[item.id] = g
        // Falsch beantwortete Karten kommen einmal 3 bis 5 Karten später wieder.
        if first, g == .again, !item.requeued, item.card.type != .explain {
            let at = min(items.count, pos + Int.random(in: 3...5))
            items.insert(Item(card: item.card, review: true, requeued: true), at: at)
        }
    }

    /// Note wird erst beim Weitergehen gespeichert, damit "Hatte ich richtig" sie noch ändern kann.
    private func commit(_ item: Item) {
        guard let g = pending[item.id] else { return }
        if !item.requeued || g != .again { app.grade(item.card.id, g) }
        if item.card.type != .explain { results.append(g) }
    }

    private func advance() {
        guard pos < items.count else { return }
        commit(items[pos])
        if pos + 1 >= items.count {
            app.finishSession()
            withAnimation { finished = true; running = false }
        } else {
            withAnimation(.easeOut(duration: 0.28)) { pos += 1 }
        }
    }

    private func endEarly() {
        if pos < items.count { commit(items[pos]) }
        if results.count >= 5 { app.finishSession() }
        withAnimation {
            running = false
            finished = !results.isEmpty
        }
    }

    // MARK: Zusammenfassung

    private var summary: some View {
        let right = results.filter { $0 != .again }.count
        let mins = max(1, Int(Date().timeIntervalSince(started) / 60))
        return ScrollView {
            VStack(spacing: 18) {
                Text("Runde geschafft").font(.system(size: 28, weight: .bold)).foregroundStyle(Theme.ink)
                    .padding(.top, 40)
                Text("\(right) von \(results.count) richtig, etwa \(mins) min")
                    .font(.system(size: 16)).foregroundStyle(Theme.ink2)
                HStack(spacing: 10) {
                    stat("\(app.streak.days)", "Tage in Folge", Theme.hot)
                    stat("\(app.sessionsToday)/\(app.settings.dailyGoal)", "Runden heute", Theme.good)
                    stat("\(app.stats().due)", "noch fällig", Theme.cold)
                }
                Button { begin(.normal) } label: { Text("Noch eine Runde") }.buttonStyle(PrimaryButtonStyle())
                Button { finished = false } label: { Text("Fertig") }.buttonStyle(PrimaryButtonStyle(filled: false))
            }
            .padding(20)
            .frame(maxWidth: 620)
            .frame(maxWidth: .infinity)
        }
    }
}
