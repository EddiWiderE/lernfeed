import Foundation
import Observation

struct ReviewLog: Codable, Hashable {
    let id: String
    let t: Date
    let g: Int

    init(id: String, t: Date, g: Int) { self.id = id; self.t = t; self.g = g }

    // Wie in der Web-App: t als Millisekunden seit 1970.
    private enum CodingKeys: String, CodingKey { case id, t, g }
    init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        id = try c.decode(String.self, forKey: .id)
        t = Date(timeIntervalSince1970: try c.decode(Double.self, forKey: .t) / 1000)
        g = try c.decode(Int.self, forKey: .g)
    }
    func encode(to e: Encoder) throws {
        var c = e.container(keyedBy: CodingKeys.self)
        try c.encode(id, forKey: .id)
        try c.encode((t.timeIntervalSince1970 * 1000).rounded(), forKey: .t)
        try c.encode(g, forKey: .g)
    }
}

struct Settings: Codable, Hashable {
    var course = "ttd-1"
    var sessionSize = 15
    var newPerSession = 5
    var dailyGoal = 3
    var focusChapter: String? = nil

    init() {}
    init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        course = try c.decodeIfPresent(String.self, forKey: .course) ?? "ttd-1"
        sessionSize = try c.decodeIfPresent(Int.self, forKey: .sessionSize) ?? 15
        newPerSession = try c.decodeIfPresent(Int.self, forKey: .newPerSession) ?? 5
        dailyGoal = try c.decodeIfPresent(Int.self, forKey: .dailyGoal) ?? 3
        focusChapter = try c.decodeIfPresent(String.self, forKey: .focusChapter)
    }
    func encode(to e: Encoder) throws {
        var c = e.container(keyedBy: CodingKeys.self)
        try c.encode(course, forKey: .course)
        try c.encode(sessionSize, forKey: .sessionSize)
        try c.encode(newPerSession, forKey: .newPerSession)
        try c.encode(dailyGoal, forKey: .dailyGoal)
        try c.encode(focusChapter, forKey: .focusChapter) // null wie im Web
    }
    private enum CodingKeys: String, CodingKey { case course, sessionSize, newPerSession, dailyGoal, focusChapter }
}

/// Gleiches JSON-Format wie der Export der Web-App (store.svelte.ts).
struct SavedState: Codable {
    var cards: [String: MemoryState] = [:]
    var log: [ReviewLog] = []
    var sessionsByDay: [String: Int] = [:]
    var jokersUsed: [String] = []
    var settings = Settings()

    init(cards: [String: MemoryState], log: [ReviewLog], sessionsByDay: [String: Int], settings: Settings) {
        self.cards = cards; self.log = log; self.sessionsByDay = sessionsByDay; self.settings = settings
    }
    init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        cards = try c.decodeIfPresent([String: MemoryState].self, forKey: .cards) ?? [:]
        log = try c.decodeIfPresent([ReviewLog].self, forKey: .log) ?? []
        sessionsByDay = try c.decodeIfPresent([String: Int].self, forKey: .sessionsByDay) ?? [:]
        jokersUsed = try c.decodeIfPresent([String].self, forKey: .jokersUsed) ?? []
        settings = try c.decodeIfPresent(Settings.self, forKey: .settings) ?? Settings()
    }
    private enum CodingKeys: String, CodingKey { case cards, log, sessionsByDay, jokersUsed, settings }
}

enum JSONDates {
    /// ISO 8601 mit Millisekunden, wie JavaScript es schreibt (Date.toJSON).
    static func encoder() -> JSONEncoder {
        let e = JSONEncoder()
        e.dateEncodingStrategy = .custom { date, enc in
            let f = ISO8601DateFormatter()
            f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            var c = enc.singleValueContainer()
            try c.encode(f.string(from: date))
        }
        return e
    }

    /// Liest ISO 8601 mit oder ohne Millisekunden und Zahlen (ms).
    static func decoder() -> JSONDecoder {
        let d = JSONDecoder()
        d.dateDecodingStrategy = .custom { dec in
            let c = try dec.singleValueContainer()
            if let ms = try? c.decode(Double.self) { return Date(timeIntervalSince1970: ms / 1000) }
            let s = try c.decode(String.self)
            let f = ISO8601DateFormatter()
            f.formatOptions = [.withInternetDateTime, .withFractionalSeconds]
            if let date = f.date(from: s) { return date }
            f.formatOptions = [.withInternetDateTime]
            if let date = f.date(from: s) { return date }
            throw DecodingError.dataCorruptedError(in: c, debugDescription: "Datum nicht lesbar: \(s)")
        }
        return d
    }
}

/// Lernstand und Planung. Gespeichert als JSON im Application-Support-Ordner der App.
@Observable
final class AppState {
    var cards: [String: MemoryState] = [:]
    var log: [ReviewLog] = []
    var sessionsByDay: [String: Int] = [:]
    var settings = Settings()

    let content = ContentStore.shared
    private static let day: TimeInterval = 86400

    init() { load() }

    // MARK: Speichern

    private var fileURL: URL {
        let dir = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0]
        try? FileManager.default.createDirectory(at: dir, withIntermediateDirectories: true)
        return dir.appendingPathComponent("lernfeed.json")
    }

    private func load() {
        guard let d = try? Data(contentsOf: fileURL) else { return }
        apply(d)
    }

    @discardableResult
    func apply(_ data: Data) -> Bool {
        guard let s = try? JSONDates.decoder().decode(SavedState.self, from: data) else { return false }
        cards = s.cards; log = s.log; sessionsByDay = s.sessionsByDay; settings = s.settings
        return true
    }

    func exportData() -> Data {
        let enc = JSONDates.encoder()
        let s = SavedState(cards: cards, log: log, sessionsByDay: sessionsByDay, settings: settings)
        return (try? enc.encode(s)) ?? Data()
    }

    func save() {
        try? exportData().write(to: fileURL, options: .atomic)
    }

    func reset() {
        cards = [:]; log = []; sessionsByDay = [:]; settings = Settings()
        save()
    }

    // MARK: Kurs

    var course: Course? { content.course(settings.course) }
    var allCards: [Card] { content.cardsByCourse[settings.course] ?? [] }

    var daysToExam: Int? {
        guard let exam = course?.examDate else { return nil }
        return max(0, Int(ceil(exam.timeIntervalSinceNow / Self.day)))
    }

    // MARK: Planung (wie src/lib/scheduler.ts)

    func grade(_ cardId: String, _ g: Grade, now: Date = Date()) {
        let exam = course?.examDate
        let maxDays = exam.map { max(1, floor($0.timeIntervalSince(now) / Self.day) - 1) } ?? 36500
        var next = FSRS.next(cards[cardId], grade: g, now: now, maxDays: maxDays)
        if let exam, next.due > exam.addingTimeInterval(-Self.day) {
            next.due = exam.addingTimeInterval(-Self.day)
        }
        cards[cardId] = next
        log.append(ReviewLog(id: cardId, t: now, g: g.rawValue))
        if log.count > 20000 { log.removeFirst(log.count - 20000) }
        save()
    }

    func isNew(_ id: String) -> Bool { cards[id] == nil }

    func isDue(_ id: String, now: Date = Date()) -> Bool {
        guard let c = cards[id] else { return false }
        if c.due <= now { return true }
        if let exam = course?.examDate, let d = daysToExam, d <= 10, let last = c.lastReview {
            return last < exam.addingTimeInterval(-10 * Self.day)
        }
        return false
    }

    func retrievability(_ id: String) -> Double {
        cards[id].map { FSRS.retrievability($0) } ?? 0
    }

    func mastered(_ id: String) -> Bool {
        guard let c = cards[id] else { return false }
        return c.phase == .review && c.stability >= 7
    }

    struct Stats { var total = 0, seen = 0, due = 0, mastered = 0 }

    func stats(chapter: String? = nil) -> Stats {
        var s = Stats()
        for c in allCards where chapter == nil || c.chapter == chapter {
            s.total += 1
            if !isNew(c.id) { s.seen += 1 }
            if isDue(c.id) { s.due += 1 }
            if mastered(c.id) { s.mastered += 1 }
        }
        return s
    }

    /// Schwäche-Wert: Fehler zählen doppelt, dazu wie unsicher die Karte gerade ist.
    func weakness(_ id: String) -> Double {
        let lapses = Double(cards[id]?.lapses ?? 0)
        return lapses * 2 + (1 - retrievability(id))
    }

    func weakCards(limit: Int = 50) -> [Card] {
        var scored: [(card: Card, score: Double)] = []
        for c in allCards where !isNew(c.id) && c.type != .explain {
            let w = weakness(c.id)
            if w > 0.35 { scored.append((c, w)) }
        }
        scored.sort { $0.score > $1.score }
        return scored.prefix(limit).map { $0.card }
    }

    // MARK: Runde zusammenstellen (wie src/lib/session.ts)

    enum Mode { case normal, weak, new }

    func buildSession(mode: Mode) -> [Card] {
        let size = settings.sessionSize
        let pool = settings.focusChapter.map { ch in allCards.filter { $0.chapter == ch } } ?? allCards
        if mode == .weak {
            return weakCards(limit: size).filter { settings.focusChapter == nil || $0.chapter == settings.focusChapter }.shuffled()
        }
        var picked = Set<String>()
        let dueAll = pool.filter { isDue($0.id) }.sorted { retrievability($0.id) < retrievability($1.id) }
        let newAvail = pool.filter { isNew($0.id) }
        let dueMax = mode == .new ? 0 : (newAvail.isEmpty ? size : Int(ceil(Double(size) * 0.6)))
        let due = Array(dueAll.prefix(dueMax))
        due.forEach { picked.insert($0.id) }

        var fresh: [Card] = []
        var n = 0
        let newMax = mode == .new ? size : settings.newPerSession
        for c in newAvail {
            if due.count + fresh.count >= size { break }
            if c.type == .explain {
                if n < newMax { fresh.append(c); picked.insert(c.id) }
                continue
            }
            if n >= newMax { break }
            fresh.append(c); picked.insert(c.id); n += 1
        }
        while fresh.count > 1, fresh.last?.type == .explain {
            picked.remove(fresh.removeLast().id)
        }
        let head = min(due.count, 2)
        var out = Array(due.prefix(head)) + fresh + Array(due.dropFirst(head)).shuffled()

        if out.count < size {
            for c in weakCards(limit: 100) where out.count < size && !picked.contains(c.id)
                && (settings.focusChapter == nil || c.chapter == settings.focusChapter) {
                out.append(c); picked.insert(c.id)
            }
        }
        if out.count < size {
            let rest = pool.filter { !picked.contains($0.id) && !isNew($0.id) && $0.type != .explain }
                .sorted { retrievability($0.id) < retrievability($1.id) }
            for c in rest where out.count < size { out.append(c); picked.insert(c.id) }
        }
        if out.count < size && mode != .new {
            for c in newAvail where out.count < size && n < newMax * 2 && !picked.contains(c.id) {
                out.append(c); picked.insert(c.id)
                if c.type != .explain { n += 1 }
            }
        }
        return out
    }

    // MARK: Tage, Streak

    static func dayKey(_ d: Date = Date()) -> String {
        let f = DateFormatter()
        f.calendar = Calendar(identifier: .gregorian)
        f.dateFormat = "yyyy-MM-dd"
        return f.string(from: d)
    }

    var sessionsToday: Int { sessionsByDay[Self.dayKey()] ?? 0 }

    func finishSession() {
        sessionsByDay[Self.dayKey(), default: 0] += 1
        save()
    }

    var reviewsToday: Int {
        let k = Self.dayKey()
        return log.filter { Self.dayKey($0.t) == k }.count
    }

    /// Tage in Folge mit mindestens einer Runde; ein Joker pro Woche überbrückt einen Fehltag.
    var streak: (days: Int, today: Bool) {
        let cal = Calendar(identifier: .gregorian)
        let has: (Date) -> Bool = { (self.sessionsByDay[Self.dayKey($0)] ?? 0) > 0 }
        var d = Date()
        let today = has(d)
        if !today { d = cal.date(byAdding: .day, value: -1, to: d)! }
        var n = 0
        var jokerUsed = false
        for _ in 0..<400 {
            if has(d) {
                n += 1
            } else {
                let prev = cal.date(byAdding: .day, value: -1, to: d)!
                if jokerUsed || !has(prev) { break }
                jokerUsed = true
            }
            d = cal.date(byAdding: .day, value: -1, to: d)!
        }
        return (n, today)
    }
}
