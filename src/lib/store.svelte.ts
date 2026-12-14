// Lernstand: liegt nur auf dem Gerät (localStorage), getrennt von den Inhalten.
// Eine korrigierte Karte behält so ihren Fortschritt, solange die ID gleich bleibt.
import type { Card as FsrsCard } from 'ts-fsrs';
import type { Grade } from './types';

const KEY = 'lernfeed.v1';

export interface ReviewLog {
  id: string;
  t: number; // Zeitstempel ms
  g: Grade;
}

export interface Settings {
  course: string;
  sessionSize: number;
  newPerSession: number;
  dailyGoal: number; // Sessions pro Tag
  focusChapter: string | null; // null = Nachholplan in Kapitel-Reihenfolge
}

export interface State {
  cards: Record<string, FsrsCard>;
  log: ReviewLog[];
  sessionsByDay: Record<string, number>; // YYYY-MM-DD -> abgeschlossene Sessions
  jokersUsed: string[]; // Tage, an denen ein Streak-Joker eingesetzt wurde
  settings: Settings;
}

const defaults: State = {
  cards: {},
  log: [],
  sessionsByDay: {},
  jokersUsed: [],
  settings: { course: 'ttd-1', sessionSize: 15, newPerSession: 5, dailyGoal: 3, focusChapter: null },
};

function revive(raw: string | null): State {
  if (!raw) return structuredClone(defaults);
  try {
    const s = JSON.parse(raw) as State;
    for (const c of Object.values(s.cards)) {
      c.due = new Date(c.due);
      if (c.last_review) c.last_review = new Date(c.last_review);
    }
    return {
      ...structuredClone(defaults),
      ...s,
      settings: { ...defaults.settings, ...s.settings },
    };
  } catch {
    return structuredClone(defaults);
  }
}

export const app = $state<State>(revive(typeof localStorage !== 'undefined' ? localStorage.getItem(KEY) : null));

export function save() {
  try {
    localStorage.setItem(KEY, JSON.stringify(app));
  } catch (e) {
    console.error('Speichern fehlgeschlagen', e);
  }
}

export function exportJson(): string {
  return JSON.stringify(app, null, 1);
}

export function importJson(raw: string): boolean {
  const s = revive(raw);
  if (!s.cards || !s.settings) return false;
  Object.assign(app, s);
  save();
  return true;
}

export function resetAll() {
  Object.assign(app, structuredClone(defaults));
  save();
}

export function dayKey(d = new Date()): string {
  const z = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())}`;
}

/** Streak: Tage in Folge mit mindestens einer Session. Ein Joker pro Kalenderwoche überbrückt einen Fehltag. */
export function streak(): { days: number; today: boolean } {
  const has = (d: Date) => (app.sessionsByDay[dayKey(d)] ?? 0) > 0;
  const d = new Date();
  const today = has(d);
  if (!today) d.setDate(d.getDate() - 1);
  let n = 0;
  let jokerWeek: string | null = null;
  for (let i = 0; i < 400; i++) {
    if (has(d)) n++;
    else {
      const wk = isoWeek(d);
      if (jokerWeek === wk || jokerWeek !== null) break;
      // Joker nur, wenn der Tag davor wieder gelernt wurde
      const prev = new Date(d);
      prev.setDate(prev.getDate() - 1);
      if (!has(prev)) break;
      jokerWeek = wk;
    }
    d.setDate(d.getDate() - 1);
  }
  return { days: n, today };
}

function isoWeek(d: Date): string {
  const t = new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()));
  const day = t.getUTCDay() || 7;
  t.setUTCDate(t.getUTCDate() + 4 - day);
  const y = new Date(Date.UTC(t.getUTCFullYear(), 0, 1));
  return `${t.getUTCFullYear()}-${Math.ceil(((+t - +y) / 864e5 + 1) / 7)}`;
}
