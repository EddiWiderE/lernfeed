// Stellt eine Feed-Session zusammen: fällige Wiederholungen, neue Karten aus dem Nachholplan, Füller aus Schwächen.
import { cardsByCourse } from './content';
import { isDue, isNew, weakCards, retrievability } from './scheduler';
import type { Card } from './types';

export interface SessionOptions {
  course: string;
  size: number;
  newMax: number;
  chapter?: string | null;
  mode?: 'normal' | 'weak' | 'new';
}

export function buildSession(o: SessionOptions): Card[] {
  const all = cardsByCourse[o.course] ?? [];
  const pool = o.chapter ? all.filter((c) => c.chapter === o.chapter) : all;
  const now = new Date();
  const picked = new Set<string>();
  const take = (c: Card) => {
    picked.add(c.id);
    return c;
  };

  if (o.mode === 'weak') {
    return shuffle(weakCards(o.course, o.size).filter((c) => !o.chapter || c.chapter === o.chapter));
  }

  // 1. Fällige Wiederholungen, am längsten überfällige zuerst
  const dueAll = pool
    .filter((c) => isDue(c.id, o.course, now))
    .sort((a, b) => retrievability(a.id, o.course) - retrievability(b.id, o.course));
  const newAvail = pool.filter((c) => isNew(c.id));
  const dueMax = o.mode === 'new' ? 0 : newAvail.length ? Math.ceil(o.size * 0.6) : o.size;
  const due = dueAll.slice(0, dueMax).map(take);

  // 2. Neue Karten in Lernreihenfolge; Kurzerklärungen zählen nicht gegen das Limit
  const fresh: Card[] = [];
  let n = 0;
  const newMax = o.mode === 'new' ? o.size : o.newMax;
  for (const c of newAvail) {
    if (due.length + fresh.length >= o.size) break;
    if (c.type === 'explain') {
      if (n < newMax) fresh.push(take(c));
      continue;
    }
    if (n >= newMax) break;
    fresh.push(take(c));
    n++;
  }

  // Erklärungen am Ende eines neuen Blocks ohne Folgekarte weglassen
  while (fresh.length && fresh[fresh.length - 1].type === 'explain' && fresh.length > 1) {
    picked.delete(fresh.pop()!.id);
  }

  // 3. Mischen: neue Karten als zusammenhängender Block zwischen die Wiederholungen
  const out: Card[] = [];
  const head = Math.min(due.length, 2);
  out.push(...due.slice(0, head), ...fresh, ...shuffle(due.slice(head)));

  // 4. Füller: Schwächen, dann die am ehesten vergessenen gesehenen Karten
  if (out.length < o.size) {
    for (const c of weakCards(o.course, 100)) {
      if (out.length >= o.size) break;
      if (!picked.has(c.id) && (!o.chapter || c.chapter === o.chapter)) out.push(take(c));
    }
  }
  if (out.length < o.size) {
    const rest = pool
      .filter((c) => !picked.has(c.id) && !isNew(c.id) && c.type !== 'explain')
      .sort((a, b) => retrievability(a.id, o.course) - retrievability(b.id, o.course));
    for (const c of rest) {
      if (out.length >= o.size) break;
      out.push(take(c));
    }
  }
  // 5. Großer Rückstand und kaum Wiederholungen: Runde mit weiteren neuen Karten auffüllen (höchstens doppeltes Limit)
  if (out.length < o.size && o.mode !== 'new') {
    for (const c of newAvail) {
      if (out.length >= o.size || n >= newMax * 2) break;
      if (picked.has(c.id)) continue;
      out.push(take(c));
      if (c.type !== 'explain') n++;
    }
  }
  return out;
}

function shuffle<T>(a: T[]): T[] {
  const r = a.slice();
  for (let i = r.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [r[i], r[j]] = [r[j], r[i]];
  }
  return r;
}
