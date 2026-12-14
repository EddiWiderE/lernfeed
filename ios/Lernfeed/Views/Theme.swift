import SwiftUI

enum Theme {
    static let bg = Color(hex: 0x0b0d10)
    static let bg2 = Color(hex: 0x13161b)
    static let card = Color(hex: 0x171b21)
    static let line = Color.white.opacity(0.09)
    static let line2 = Color.white.opacity(0.16)
    static let ink = Color(hex: 0xf1f2f4)
    static let ink2 = Color(hex: 0xa9b0ba)
    static let ink3 = Color(hex: 0x6e7681)
    static let hot = Color(hex: 0xff7a45)
    static let warm = Color(hex: 0xffb547)
    static let cold = Color(hex: 0x4fc3ff)
    static let good = Color(hex: 0x3ddc97)
    static let bad = Color(hex: 0xff5c6c)
    static let lime = Color(hex: 0xdcff8c)
}

extension Color {
    init(hex: UInt32) {
        self.init(red: Double((hex >> 16) & 0xff) / 255, green: Double((hex >> 8) & 0xff) / 255, blue: Double(hex & 0xff) / 255)
    }
}

struct Chip: View {
    let text: String
    var color: Color = Theme.ink2
    var tint: Color? = nil
    var body: some View {
        Text(text)
            .font(.system(size: 12, weight: .semibold))
            .foregroundStyle(color)
            .padding(.horizontal, 10).padding(.vertical, 5)
            .background(Capsule().fill((tint ?? .white).opacity(tint == nil ? 0.06 : 0.14)))
            .overlay(Capsule().stroke((tint ?? .white).opacity(tint == nil ? 0.09 : 0.4), lineWidth: 1))
    }
}

struct PrimaryButtonStyle: ButtonStyle {
    var color: Color = Theme.hot
    var filled = true
    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .font(.system(size: 15, weight: .semibold))
            .frame(maxWidth: .infinity)
            .padding(.vertical, 13)
            .foregroundStyle(filled ? Color(hex: 0x1a0d06) : Theme.ink)
            .background(RoundedRectangle(cornerRadius: 14).fill(filled ? color : Theme.bg2))
            .overlay(RoundedRectangle(cornerRadius: 14).stroke(filled ? color : Theme.line2, lineWidth: 1))
            .scaleEffect(configuration.isPressed ? 0.97 : 1)
    }
}

struct Panel<Content: View>: View {
    @ViewBuilder var content: Content
    var body: some View {
        content
            .padding(16)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(RoundedRectangle(cornerRadius: 18).fill(Theme.card))
            .overlay(RoundedRectangle(cornerRadius: 18).stroke(Theme.line, lineWidth: 1))
    }
}

struct ProgressBar: View {
    var parts: [(Double, Color)]
    var body: some View {
        GeometryReader { g in
            HStack(spacing: 0) {
                ForEach(Array(parts.enumerated()), id: \.offset) { _, p in
                    Rectangle().fill(p.1).frame(width: max(0, g.size.width * min(1, p.0)))
                }
                Spacer(minLength: 0)
            }
        }
        .frame(height: 6)
        .background(Color.white.opacity(0.08))
        .clipShape(Capsule())
    }
}
