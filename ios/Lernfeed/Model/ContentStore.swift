import Foundation

/// Lädt die Inhalte aus dem App-Bundle (Ordner "content", identisch mit der Web-App).
final class ContentStore {
    static let shared = ContentStore()

    let courses: [Course]
    private(set) var cardsByCourse: [String: [Card]] = [:]
    private(set) var formulasByCourse: [String: [Formula]] = [:]
    private(set) var cardIndex: [String: Card] = [:]

    private init() {
        let dec = JSONDecoder()
        guard let root = Bundle.main.url(forResource: "content", withExtension: nil),
              let data = try? Data(contentsOf: root.appendingPathComponent("courses.json")),
              let courses = try? dec.decode([Course].self, from: data)
        else {
            self.courses = []
            return
        }
        self.courses = courses
        for c in courses {
            var list: [Card] = []
            for ch in c.chapters.sorted(by: { $0.order < $1.order }) {
                let url = root.appendingPathComponent(c.id).appendingPathComponent("\(ch.id).json")
                if let d = try? Data(contentsOf: url), let cards = try? dec.decode([Card].self, from: d) {
                    list.append(contentsOf: cards)
                }
            }
            cardsByCourse[c.id] = list
            for card in list { cardIndex[card.id] = card }
            let fu = root.appendingPathComponent(c.id).appendingPathComponent("formeln.json")
            if let d = try? Data(contentsOf: fu), let f = try? dec.decode([Formula].self, from: d) {
                formulasByCourse[c.id] = f
            }
        }
    }

    func course(_ id: String) -> Course? { courses.first { $0.id == id } }

    /// URL einer Datei aus public/ (Abbildungen, Labor), im Bundle unter "web".
    static func webURL(_ path: String) -> URL? {
        Bundle.main.url(forResource: "web", withExtension: nil)?.appendingPathComponent(path)
    }
}
