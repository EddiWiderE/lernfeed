import Foundation

/// Lernstand einer Karte (entspricht dem Card-Objekt von ts-fsrs in der Web-App).
struct MemoryState: Codable, Hashable {
    enum Phase: Int, Codable { case new = 0, learning = 1, review = 2, relearning = 3 }
    var due: Date
    var stability: Double = 0
    var difficulty: Double = 0
    var reps: Int = 0
    var lapses: Int = 0
    var phase: Phase = .new
    var lastReview: Date? = nil
    var step: Int = 0

    init(due: Date, stability: Double = 0, difficulty: Double = 0, reps: Int = 0, lapses: Int = 0,
         phase: Phase = .new, lastReview: Date? = nil, step: Int = 0) {
        self.due = due; self.stability = stability; self.difficulty = difficulty; self.reps = reps
        self.lapses = lapses; self.phase = phase; self.lastReview = lastReview; self.step = step
    }

    // Gleiche Feldnamen wie ts-fsrs, damit Export und Import zwischen Web und App funktionieren.
    private enum CodingKeys: String, CodingKey {
        case due, stability, difficulty, reps, lapses
        case phase = "state", lastReview = "last_review", step = "learning_steps"
        case elapsedDays = "elapsed_days", scheduledDays = "scheduled_days"
    }

    init(from d: Decoder) throws {
        let c = try d.container(keyedBy: CodingKeys.self)
        due = try c.decode(Date.self, forKey: .due)
        stability = try c.decodeIfPresent(Double.self, forKey: .stability) ?? 0
        difficulty = try c.decodeIfPresent(Double.self, forKey: .difficulty) ?? 0
        reps = try c.decodeIfPresent(Int.self, forKey: .reps) ?? 0
        lapses = try c.decodeIfPresent(Int.self, forKey: .lapses) ?? 0
        phase = Phase(rawValue: try c.decodeIfPresent(Int.self, forKey: .phase) ?? 0) ?? .new
        lastReview = try c.decodeIfPresent(Date.self, forKey: .lastReview)
        step = try c.decodeIfPresent(Int.self, forKey: .step) ?? 0
    }

    func encode(to e: Encoder) throws {
        var c = e.container(keyedBy: CodingKeys.self)
        try c.encode(due, forKey: .due)
        try c.encode(stability, forKey: .stability)
        try c.encode(difficulty, forKey: .difficulty)
        try c.encode(reps, forKey: .reps)
        try c.encode(lapses, forKey: .lapses)
        try c.encode(phase.rawValue, forKey: .phase)
        try c.encodeIfPresent(lastReview, forKey: .lastReview)
        try c.encode(step, forKey: .step)
        let elapsed = lastReview.map { max(0, Int(Date().timeIntervalSince($0) / 86400)) } ?? 0
        let scheduled = lastReview.map { max(0, Int(due.timeIntervalSince($0) / 86400)) } ?? 0
        try c.encode(elapsed, forKey: .elapsedDays)
        try c.encode(scheduled, forKey: .scheduledDays)
    }
}

/// FSRS-5 mit Standardgewichten, Lernschritten 1 und 10 Minuten, Wiederlernen 10 Minuten.
/// Gleiche Logik wie ts-fsrs in der Web-App, nur ohne Zufallsstreuung.
enum FSRS {
    static let w: [Double] = [0.40255, 1.18385, 3.173, 15.69105, 7.1949, 0.5345, 1.4604, 0.0046, 1.54575, 0.1192,
                              1.01925, 1.9395, 0.11, 0.29605, 2.2698, 0.2315, 2.9898, 0.51655, 0.6621]
    static let decay = -0.5
    static let factor = 19.0 / 81.0
    static let retention = 0.9
    static let learningSteps: [Double] = [1, 10] // Minuten
    static let relearningSteps: [Double] = [10]

    static func retrievability(_ s: MemoryState, now: Date = Date()) -> Double {
        guard s.phase != .new, let last = s.lastReview, s.stability > 0 else { return 0 }
        let t = max(0, now.timeIntervalSince(last) / 86400)
        return pow(1 + factor * t / s.stability, decay)
    }

    private static func clampD(_ d: Double) -> Double { min(10, max(1, d)) }
    private static func initS(_ g: Grade) -> Double { max(0.1, w[g.rawValue - 1]) }
    private static func initD(_ g: Grade) -> Double { clampD(w[4] - exp(w[5] * Double(g.rawValue - 1)) + 1) }

    private static func nextD(_ d: Double, _ g: Grade) -> Double {
        let delta = -w[6] * Double(g.rawValue - 3)
        let damped = d + delta * (10 - d) / 9
        return clampD(w[7] * initD(.easy) + (1 - w[7]) * damped)
    }

    private static func recallS(_ d: Double, _ s: Double, _ r: Double, _ g: Grade) -> Double {
        let hard = g == .hard ? w[15] : 1
        let easy = g == .easy ? w[16] : 1
        return s * (1 + exp(w[8]) * (11 - d) * pow(s, -w[9]) * (exp(w[10] * (1 - r)) - 1) * hard * easy)
    }

    private static func forgetS(_ d: Double, _ s: Double, _ r: Double) -> Double {
        min(s, w[11] * pow(d, -w[12]) * (pow(s + 1, w[13]) - 1) * exp(w[14] * (1 - r)))
    }

    /// Intervall in Tagen für die Zielbehaltensrate (bei 0,9 gleich der Stabilität).
    static func interval(_ s: Double, maxDays: Double) -> Double {
        let i = s / factor * (pow(retention, 1 / decay) - 1)
        return min(maxDays, max(1, i.rounded()))
    }

    static func next(_ cur: MemoryState?, grade g: Grade, now: Date = Date(), maxDays: Double = 36500) -> MemoryState {
        var s = cur ?? MemoryState(due: now)
        // Gedächtnismodell
        if s.phase == .new {
            s.stability = initS(g)
            s.difficulty = initD(g)
        } else {
            let elapsed = s.lastReview.map { now.timeIntervalSince($0) / 86400 } ?? 0
            let r = retrievability(s, now: now)
            s.difficulty = nextD(s.difficulty, g)
            if elapsed < 1 {
                s.stability = max(0.1, s.stability * exp(w[17] * (Double(g.rawValue) - 3 + w[18])))
            } else if g == .again {
                s.stability = max(0.1, forgetS(s.difficulty, s.stability, r))
            } else {
                s.stability = recallS(s.difficulty, s.stability, r, g)
            }
        }
        // Planung
        let minutes: (Double) -> Date = { now.addingTimeInterval($0 * 60) }
        let days: (Double) -> Date = { now.addingTimeInterval($0 * 86400) }
        switch s.phase {
        case .new, .learning, .relearning:
            let steps = s.phase == .relearning ? relearningSteps : learningSteps
            if s.phase == .new { s.phase = .learning; s.step = 0 }
            switch g {
            case .again:
                s.step = 0
                s.due = minutes(steps[0])
            case .hard:
                let m = (s.step == 0 && steps.count > 1) ? (steps[0] + steps[1]) / 2 : steps[min(s.step, steps.count - 1)]
                s.due = minutes(m)
            case .good:
                if s.step + 1 < steps.count {
                    s.step += 1
                    s.due = minutes(steps[s.step])
                } else {
                    s.phase = .review
                    s.due = days(interval(s.stability, maxDays: maxDays))
                }
            case .easy:
                s.phase = .review
                s.due = days(interval(s.stability, maxDays: maxDays))
            }
        case .review:
            if g == .again {
                s.lapses += 1
                s.phase = .relearning
                s.step = 0
                s.due = minutes(relearningSteps[0])
            } else {
                s.due = days(interval(s.stability, maxDays: maxDays))
            }
        }
        s.reps += 1
        s.lastReview = now
        return s
    }
}
