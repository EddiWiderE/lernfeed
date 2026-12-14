// Inhaltsformat: eine Karte im Feed. Die JSON-Dateien unter content/ folgen diesem Schema.

export type CardType = 'explain' | 'flash' | 'mc' | 'formula' | 'numeric' | 'sim' | 'diagram';

export interface BaseCard {
  id: string;
  type: CardType;
  chapter: string; // z. B. "k3"
  ref?: string; // Quelle, z. B. "V5 · VÜ 1 A2"
  tags?: string[];
  prompt: string; // Markdown-light + LaTeX in $...$ / $$...$$
  explain?: string; // Begründung / Lösungsweg nach dem Aufdecken
  img?: string; // Pfad unter public/, z. B. "figs/f_zustand.png"
}

export interface ExplainCard extends BaseCard {
  type: 'explain';
  title: string;
}

export interface FlashCard extends BaseCard {
  type: 'flash';
  answer: string;
}

export interface ChoiceCard extends BaseCard {
  type: 'mc' | 'formula' | 'diagram' | 'sim';
  options: string[];
  correct: number;
  sim?: { mode: string }; // nur bei type "sim": Modus im TTD-Labor
}

export interface NumericCard extends BaseCard {
  type: 'numeric';
  given?: string;
  value: number;
  unit: string;
  tol: number; // relative Toleranz, 0.01 = ±1 %
  hint?: string;
}

export type Card = ExplainCard | FlashCard | ChoiceCard | NumericCard;

export interface Chapter {
  id: string;
  title: string;
  lectures: string; // "V3–V5"
  order: number;
  sims?: string[];
}

export interface Course {
  id: string;
  title: string;
  short: string;
  exam?: string; // ISO-Datum
  color: string;
  chapters: Chapter[];
  labs?: { id: string; name: string; ref: string }[]; // Modi im Labor (Hash in labor/<file>)
  labFile?: string; // z. B. "labor/ttd-labor.html"
}

/** Ergebnis einer Antwort: 1 = nochmal, 2 = schwer, 3 = gut, 4 = leicht (wie FSRS-Rating) */
export type Grade = 1 | 2 | 3 | 4;
