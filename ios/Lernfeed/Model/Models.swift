import Foundation

/// Kartentypen wie in der Web-App (content/*/k*.json).
enum CardType: String, Codable {
    case explain, flash, mc, formula, numeric, sim, diagram
}

struct SimRef: Codable, Hashable {
    let mode: String
}

/// Eine Karte. Alle Felder außer id, type, chapter und prompt sind je nach Typ optional.
struct Card: Codable, Identifiable, Hashable {
    let id: String
    let type: CardType
    let chapter: String
    let prompt: String
    var ref: String?
    var title: String?
    var img: String?
    var explain: String?
    var answer: String?
    var options: [String]?
    var correct: Int?
    var sim: SimRef?
    var given: String?
    var value: Double?
    var unit: String?
    var tol: Double?
    var hint: String?

    var isChoice: Bool { [.mc, .formula, .diagram, .sim].contains(type) }

    var typeLabel: String {
        switch type {
        case .explain: return "Kurzerklärung"
        case .flash: return "Merkkarte"
        case .mc: return "Multiple Choice"
        case .formula: return "Formel"
        case .numeric: return "Rechenhäppchen"
        case .sim: return "Mini-Sim"
        case .diagram: return "Diagramm"
        }
    }
}

struct Chapter: Codable, Identifiable, Hashable {
    let id: String
    let title: String
    let lectures: String
    let order: Int
    var sims: [String]?
}

struct Lab: Codable, Identifiable, Hashable {
    let id: String
    let name: String
    let ref: String
}

struct Course: Codable, Identifiable, Hashable {
    let id: String
    let title: String
    let short: String
    var exam: String?
    let color: String
    let chapters: [Chapter]
    var labs: [Lab]?
    var labFile: String?

    var examDate: Date? {
        guard let exam else { return nil }
        let f = ISO8601DateFormatter()
        f.formatOptions = [.withInternetDateTime]
        return f.date(from: exam)
    }
}

struct Formula: Codable, Hashable {
    let chapter: String
    let title: String
    let tex: String
    var note: String?
}

/// Bewertung wie bei FSRS: 1 nochmal, 2 schwer, 3 gut, 4 leicht.
enum Grade: Int, Codable, CaseIterable {
    case again = 1, hard = 2, good = 3, easy = 4
}
