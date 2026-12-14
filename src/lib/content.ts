// Lädt alle Inhalte aus content/ zur Build-Zeit (offline verfügbar, kein Server nötig).
import type { Card, Course } from './types';
import coursesRaw from '../../content/courses.json';

const files = import.meta.glob('../../content/*/*.json', { eager: true, import: 'default' }) as Record<
  string,
  unknown
>;

export const courses: Course[] = coursesRaw as Course[];

/** Karten je Fach, in Lernreihenfolge (Kapitel-Reihenfolge, dann Reihenfolge in der Datei). */
export const cardsByCourse: Record<string, Card[]> = {};
export const cardIndex: Record<string, Card & { course: string }> = {};
export interface Formula {
  chapter: string;
  title: string;
  tex: string;
  note?: string;
}
export const formulasByCourse: Record<string, Formula[]> = {};

for (const c of courses) {
  const order = new Map(c.chapters.map((ch) => [ch.id, ch.order]));
  const list: Card[] = [];
  for (const [path, data] of Object.entries(files)) {
    const m = path.match(/content\/([^/]+)\/([^/]+)\.json$/);
    if (!m || m[1] !== c.id) continue;
    if (m[2] === 'formeln') {
      formulasByCourse[c.id] = data as Formula[];
      continue;
    }
    list.push(...(data as Card[]));
  }
  list.sort((a, b) => (order.get(a.chapter) ?? 99) - (order.get(b.chapter) ?? 99));
  cardsByCourse[c.id] = list;
  for (const card of list) {
    if (cardIndex[card.id]) console.warn('Doppelte Karten-ID', card.id);
    cardIndex[card.id] = { ...card, course: c.id };
  }
}

export function courseById(id: string): Course | undefined {
  return courses.find((c) => c.id === id);
}
