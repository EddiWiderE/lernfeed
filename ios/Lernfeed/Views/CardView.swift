import SwiftUI

/// Eine Karte im Feed. Gleicher Ablauf wie src/components/CardView.svelte.
struct CardView: View {
    let card: Card
    let review: Bool
    let onAnswer: (Grade) -> Void
    let onOpenSim: (String) -> Void

    @State private var done = false
    @State private var revealed = false
    @State private var picked: Int? = nil
    @State private var input = ""
    @State private var showHint = false
    @State private var usedHint = false
    @State private var numResult: Bool? = nil
    @State private var overridden = false
    @FocusState private var focused: Bool

    private var chapterLabel: String {
        "Kap. " + card.chapter.dropFirst()
    }

    private var typeTint: Color {
        switch card.type {
        case .sim: return Theme.cold
        case .numeric: return Theme.warm
        default: return Theme.hot
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            header
            if card.type == .explain, let title = card.title {
                Text(title).font(.system(size: 23, weight: .bold)).foregroundStyle(Theme.ink)
            }
            if card.type == .numeric, let given = card.given {
                RichText(text: given, size: 14.5, color: "#a9b0ba")
                    .padding(.horizontal, 12).padding(.vertical, 10)
                    .background(RoundedRectangle(cornerRadius: 12).fill(Color.white.opacity(0.04)))
            }
            if card.type == .explain {
                image
                RichText(text: card.prompt)
            } else {
                RichText(text: card.prompt, size: 18.5, weight: 500)
                image
            }
            switch card.type {
            case .flash: flash
            case .mc, .formula, .diagram, .sim: choice
            case .numeric: numeric
            case .explain:
                if !done {
                    Button("Verstanden") { finish(.good) }.buttonStyle(PrimaryButtonStyle())
                }
            }
        }
        .padding(18)
        .frame(maxWidth: 620, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 22).fill(Theme.card))
        .overlay(RoundedRectangle(cornerRadius: 22).stroke(card.type == .numeric ? Theme.warm.opacity(0.25) : card.type == .sim ? Theme.cold.opacity(0.3) : Theme.line, lineWidth: 1))
        .shadow(color: .black.opacity(0.35), radius: 30, y: 20)
    }

    private var header: some View {
        HStack(spacing: 6) {
            Chip(text: card.typeLabel, color: Theme.ink, tint: typeTint)
            Chip(text: chapterLabel)
            if review { Chip(text: "Wiederholung", color: Theme.lime) }
            Spacer(minLength: 4)
            if let ref = card.ref {
                Text(ref).font(.system(size: 11.5)).foregroundStyle(Theme.ink3).lineLimit(1)
            }
        }
    }

    @ViewBuilder private var image: some View {
        if let img = card.img, let url = ContentStore.webURL(img), let ui = UIImage(contentsOfFile: url.path) {
            Image(uiImage: ui).resizable().scaledToFit()
                .padding(6)
                .background(RoundedRectangle(cornerRadius: 12).fill(.white))
        }
    }

    // MARK: Merkkarte
    @ViewBuilder private var flash: some View {
        if !revealed {
            Button { withAnimation { revealed = true } } label: {
                Text("Tippen zum Aufdecken").font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.ink2)
                    .frame(maxWidth: .infinity).padding(.vertical, 34)
                    .overlay(RoundedRectangle(cornerRadius: 16).stroke(style: StrokeStyle(lineWidth: 1.5, dash: [6])).foregroundStyle(Theme.line2))
            }
        } else {
            RichText(text: card.answer ?? "")
                .padding(12)
                .background(RoundedRectangle(cornerRadius: 14).fill(Theme.good.opacity(0.07)))
                .overlay(RoundedRectangle(cornerRadius: 14).stroke(Theme.good.opacity(0.25)))
            if let e = card.explain { explainBox(e, ok: true) }
            if !done {
                HStack(spacing: 8) {
                    rate("Nochmal", .again, Theme.bad)
                    rate("Schwer", .hard, Theme.warm)
                    rate("Gut", .good, Theme.good)
                    rate("Leicht", .easy, Theme.cold)
                }
            }
        }
    }

    private func rate(_ t: String, _ g: Grade, _ c: Color) -> some View {
        Button { finish(g) } label: {
            Text(t).font(.system(size: 14, weight: .semibold)).foregroundStyle(c)
                .frame(maxWidth: .infinity).padding(.vertical, 13)
                .background(RoundedRectangle(cornerRadius: 12).fill(Theme.bg2))
                .overlay(RoundedRectangle(cornerRadius: 12).stroke(Theme.line2))
        }
    }

    // MARK: Auswahl
    @ViewBuilder private var choice: some View {
        if card.type == .sim, let mode = card.sim?.mode {
            Button { onOpenSim(mode) } label: {
                Label("Simulation öffnen", systemImage: "play.fill")
                    .font(.system(size: 15, weight: .semibold)).foregroundStyle(Theme.cold)
                    .padding(.vertical, 12).padding(.horizontal, 18)
                    .background(RoundedRectangle(cornerRadius: 14).fill(Theme.bg2))
                    .overlay(RoundedRectangle(cornerRadius: 14).stroke(Theme.cold.opacity(0.5)))
            }
        }
        VStack(spacing: 8) {
            ForEach(Array((card.options ?? []).enumerated()), id: \.offset) { i, o in
                option(i, o)
            }
        }
        if picked != nil, let e = card.explain { explainBox(e, ok: picked == card.correct) }
    }

    private func option(_ i: Int, _ text: String) -> some View {
        let right = picked != nil && i == card.correct
        let wrong = picked == i && i != card.correct
        let dim = picked != nil && !right && !wrong
        return Button {
            guard picked == nil else { return }
            picked = i
            finish(i == card.correct ? .good : .again)
        } label: {
            HStack(spacing: 12) {
                Text(String(UnicodeScalar(65 + i)!)).font(.system(size: 13, weight: .bold))
                    .foregroundStyle(right ? Color(hex: 0x062014) : Theme.ink2)
                    .frame(width: 26, height: 26)
                    .background(RoundedRectangle(cornerRadius: 8).fill(right ? Theme.good : Color.white.opacity(0.07)))
                RichText(text: text, size: 16)
            }
            .padding(.horizontal, 14).padding(.vertical, 10)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(RoundedRectangle(cornerRadius: 14).fill(right ? Theme.good.opacity(0.14) : wrong ? Theme.bad.opacity(0.14) : Theme.bg2))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(right ? Theme.good : wrong ? Theme.bad : Theme.line2))
            .opacity(dim ? 0.45 : 1)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }

    // MARK: Zahl
    @ViewBuilder private var numeric: some View {
        HStack(spacing: 8) {
            TextField("Ergebnis", text: $input)
                .keyboardType(.numbersAndPunctuation)
                .font(.system(size: 18, design: .monospaced))
                .padding(13)
                .background(RoundedRectangle(cornerRadius: 14).fill(Theme.bg2))
                .overlay(RoundedRectangle(cornerRadius: 14).stroke(numResult == true ? Theme.good : numResult == false ? Theme.bad : Theme.line2))
                .disabled(done)
                .focused($focused)
                .onSubmit(check)
            if let unit = card.unit, !unit.isEmpty {
                RichText(text: "$\\mathrm{\(unit)}$", size: 16, color: "#a9b0ba").frame(width: 80)
            }
            if !done {
                Button("Prüfen", action: check).buttonStyle(PrimaryButtonStyle()).frame(width: 96)
                    .disabled(input.trimmingCharacters(in: .whitespaces).isEmpty)
            }
        }
        if !done, let hint = card.hint {
            if showHint {
                RichText(text: hint, size: 15, color: "#ffb547")
            } else {
                Button("Tipp anzeigen") { showHint = true; usedHint = true }
                    .font(.system(size: 14, weight: .semibold)).foregroundStyle(Theme.warm)
            }
        }
        if let ok = numResult {
            VStack(alignment: .leading, spacing: 6) {
                Text("\(ok ? "✓ Richtig" : "✗ Lösung"): \(fmt(card.value ?? 0)) ")
                    .font(.system(size: 16, weight: .semibold, design: .monospaced)).foregroundStyle(Theme.ink)
                + Text(card.unit.map { $0.replacingOccurrences(of: "\\,", with: " ").replacingOccurrences(of: "{}^\\circ ", with: "°").replacingOccurrences(of: "^3", with: "³").replacingOccurrences(of: "\\%", with: "%") } ?? "")
                    .font(.system(size: 16, design: .monospaced)).foregroundStyle(Theme.ink2)
                if let e = card.explain { RichText(text: e, size: 15, color: "#a9b0ba") }
                if !ok && !overridden {
                    Button("Hatte ich richtig (Tippfehler)") {
                        overridden = true
                        numResult = true
                        onAnswer(.good)
                    }.font(.system(size: 14, weight: .semibold)).foregroundStyle(Theme.warm)
                }
            }
            .padding(.leading, 12)
            .overlay(Rectangle().fill(ok ? Theme.good : Theme.bad).frame(width: 3), alignment: .leading)
        }
    }

    private func check() {
        guard !done, let v = Self.parse(input), let target = card.value else { return }
        focused = false
        let ok = abs(v - target) <= abs(target) * (card.tol ?? 0.01) + 1e-12
        numResult = ok
        finish(ok ? (usedHint ? .hard : .good) : .again)
    }

    /// Deutsches Zahlenformat: Komma als Dezimaltrenner, Punkt als Tausender, auch 1,5e3.
    static func parse(_ s: String) -> Double? {
        var t = s.trimmingCharacters(in: .whitespaces).replacingOccurrences(of: " ", with: "").replacingOccurrences(of: "−", with: "-")
        if t.contains(",") { t = t.replacingOccurrences(of: ".", with: "").replacingOccurrences(of: ",", with: ".") }
        return Double(t)
    }

    private func fmt(_ x: Double) -> String {
        let f = NumberFormatter()
        f.locale = Locale(identifier: "de_DE")
        f.numberStyle = .decimal
        f.usesSignificantDigits = true
        f.maximumSignificantDigits = 5
        return (f.string(from: NSNumber(value: x)) ?? "\(x)").replacingOccurrences(of: "-", with: "−")
    }

    private func explainBox(_ e: String, ok: Bool) -> some View {
        RichText(text: e, size: 15, color: "#a9b0ba")
            .padding(.leading, 12)
            .overlay(Rectangle().fill(ok ? Theme.good : Theme.bad).frame(width: 3), alignment: .leading)
    }

    private func finish(_ g: Grade) {
        guard !done else { return }
        done = true
        onAnswer(g)
    }
}
