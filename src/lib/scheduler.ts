// Wiederholungsplanung mit FSRS, gedeckelt auf den Klausurtermin.
import { fsrs, generatorParameters, createEmptyCard, Rating, State, type Card as FsrsCard, type Grade as FGrade } from 'ts-fsrs';
import { app, save, dayKey } from './store.svelte';
import { cardsByCourse, courseById } from './content';
import type { Card, Grade } from './types';

const DAY = 864e5;

function engine(courseId: string) {
  const exam = courseById(courseId)?.exam;
  const daysLeft = exam ? Math.max(1, Math.floor((Date.parse(exam) - Date.now()) / DAY)) : 36500;
  return {
    f: fsrs(generatorParameters({ request_retention: 0.9, maximum_interval: Math.max(1, daysLeft - 1), enable_fuzz: true })),
    exam: exam ? new Date(exam) : null,
    daysLeft,
  };
}

export function grade(cardId: string, courseId: string, g: Grade) {
  const { f, exam } = engine(courseId);
  const now = new Date();
  const cur = app.cards[cardId] ?? createEmptyCard(now);
  const next = f.next(cur, now, g as unknown as FGrade).card;
  // Kein Termin nach der Klausur: spätestens am Vortag nochmal
  if (exam && next.due.getTime() > exam.getTime() - DAY) next.due = new Date(exam.getTime() - DAY);
  app.cards[cardId] = next;
  app.log.push({ id: cardId, t: now.getTime(), g });
  if (app.log.length > 20000) app.log.splice(0, app.log.length - 20000);
  save();
}

export function isNew(id: string) {
  return !app.cards[id];
}

/** Abrufwahrscheinlichkeit jetzt (0..1); neue Karten = 0. */
export function retrievability(id: string, courseId: string): number {
  const c = app.cards[id];
  if (!c) return 0;
  return engine(courseId).f.get_retrievability(c, new Date(), false) as number;
}

export function isDue(id: string, courseId: string, now = new Date()): boolean {
  const c = app.cards[id];
  if (!c) return false;
  if (c.due.getTime() <= now.getTime()) return true;
  // Klausurmodus: in den letzten 10 Tagen jede Karte mindestens einmal
  const { exam, daysLeft } = engine(courseId);
  if (exam && daysLeft <= 10 && c.last_review) {
    return c.last_review.getTime() < exam.getTime() - 10 * DAY;
  }
  return false;
}

export function lapses(id: string): number {
  return app.cards[id]?.lapses ?? 0;
}

export function mastered(id: string): boolean {
  const c = app.cards[id];
  return !!c && c.state === State.Review && c.stability >= 7;
}

export interface Stats {
  total: number;
  seen: number;
  due: number;
  mastered: number;
}

export function chapterStats(courseId: string, chapterId?: string): Stats {
  const list = (cardsByCourse[courseId] ?? []).filter((c) => !chapterId || c.chapter === chapterId);
  const now = new Date();
  let seen = 0,
    due = 0,
    m = 0;
  for (const c of list) {
    if (!isNew(c.id)) seen++;
    if (isDue(c.id, courseId, now)) due++;
    if (mastered(c.id)) m++;
  }
  return { total: list.length, seen, due, mastered: m };
}

export function reviewsToday(): number {
  const k = dayKey();
  return app.log.filter((l) => dayKey(new Date(l.t)) === k).length;
}

export function weakCards(courseId: string, limit = 50): Card[] {
  return (cardsByCourse[courseId] ?? [])
    .filter((c) => !isNew(c.id) && c.type !== 'explain')
    .map((c) => ({ c, score: lapses(c.id) * 2 + (1 - retrievability(c.id, courseId)) }))
    .filter((x) => x.score > 0.35)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit)
    .map((x) => x.c);
}

export { Rating };
