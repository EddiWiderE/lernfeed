<script lang="ts">
  import { onDestroy, untrack } from 'svelte';
  import CardView from './CardView.svelte';
  import { buildSession } from '../lib/session';
  import { grade as commitGrade, isNew } from '../lib/scheduler';
  import { app, save, dayKey, streak } from '../lib/store.svelte';
  import { courseById, cardIndex } from '../lib/content';
  import type { Card, Grade } from '../lib/types';

  interface Props {
    nonce: number; // erhöht = neue Session
    mode: 'normal' | 'weak' | 'new';
    onformulas: () => void;
    onopensim: (mode: string) => void;
    onexit: () => void;
  }
  let { nonce, mode, onformulas, onopensim, onexit }: Props = $props();

  interface Item {
    key: string;
    card: Card;
    review: boolean;
    grade: Grade | null;
    committed: boolean;
    requeued: boolean;
  }

  let items = $state<Item[]>([]);
  let shown = $state(1);
  let current = $state(0);
  let started = $state(Date.now());
  let finished = $state(false);
  let scroller: HTMLDivElement | undefined = $state();

  const course = $derived(courseById(app.settings.course));
  const daysLeft = $derived(
    course?.exam ? Math.max(0, Math.ceil((Date.parse(course.exam) - Date.now()) / 864e5)) : null,
  );
  const focusName = $derived(
    app.settings.focusChapter ? course?.chapters.find((c) => c.id === app.settings.focusChapter)?.title : null,
  );

  function start() {
    commitAll();
    // Vorschau einzelner Karten über die Adresse, z. B. #karte=ttd1-k3-feder (zum Prüfen von Inhalten)
    const preview = location.hash.startsWith('#karte=')
      ? location.hash.slice(7).split(',').map((id) => cardIndex[decodeURIComponent(id)]).filter(Boolean)
      : null;
    const cards = preview?.length ? preview : buildSession({
      course: app.settings.course,
      size: app.settings.sessionSize,
      newMax: app.settings.newPerSession,
      chapter: app.settings.focusChapter,
      mode,
    });
    items = cards.map((c, i) => ({
      key: `${c.id}#${i}`,
      card: c,
      review: !isNew(c.id),
      grade: null,
      committed: false,
      requeued: false,
    }));
    shown = 1;
    current = 0;
    finished = false;
    started = Date.now();
    scroller?.scrollTo({ top: 0 });
  }

  $effect(() => {
    nonce;
    mode;
    untrack(start);
  });

  function commit(i: number) {
    const it = items[i];
    if (!it || it.grade === null || it.committed) return;
    it.committed = true;
    commitGrade(it.card.id, app.settings.course, it.grade);
  }
  function commitAll() {
    for (let i = 0; i < items.length; i++) commit(i);
  }
  onDestroy(commitAll);

  function answer(i: number, g: Grade) {
    const it = items[i];
    const first = it.grade === null;
    it.grade = g;
    if (it.committed) {
      // Korrektur nach dem Festschreiben (z. B. Tippfehler): neu bewerten
      it.committed = false;
    }
    // Falsch beantwortet: einmal in derselben Session 3 bis 5 Karten später wiederholen
    if (g === 1 && !it.requeued && it.card.type !== 'explain') {
      it.requeued = true;
      const at = Math.min(items.length, i + 3 + Math.floor(Math.random() * 3));
      items.splice(at, 0, {
        key: `${it.card.id}#r${Date.now()}`,
        card: it.card,
        review: true,
        grade: null,
        committed: false,
        requeued: true,
      });
    } else if (g > 1 && it.requeued && !first) {
      // Korrektur: eingefügte Wiederholung wieder entfernen, falls noch nicht erreicht
      const j = items.findIndex((x, k) => k > i && x.card.id === it.card.id && x.grade === null && k >= shown);
      if (j > 0) items.splice(j, 1);
    }
    if (first && i === shown - 1) shown = Math.min(items.length + 1, shown + 1);
  }

  async function next() {
    if (!scroller) return;
    const h = scroller.clientHeight;
    scroller.scrollTo({ top: (current + 1) * h, behavior: 'smooth' });
  }

  function onScroll() {
    if (!scroller) return;
    const idx = Math.round(scroller.scrollTop / scroller.clientHeight);
    if (idx !== current) {
      for (let i = 0; i < idx; i++) commit(i);
      current = idx;
      if (idx >= items.length && !finished && items.length) finishSession();
    }
  }

  function finishSession() {
    finished = true;
    commitAll();
    const k = dayKey();
    app.sessionsByDay[k] = (app.sessionsByDay[k] ?? 0) + 1;
    save();
  }

  function onKey(e: KeyboardEvent) {
    if ((e.target as HTMLElement)?.tagName === 'INPUT') return;
    if (e.key === 'ArrowDown' || e.key === 'PageDown' || e.key === ' ') {
      const it = items[current];
      if (current < shown - 1 || (it && it.grade !== null)) {
        e.preventDefault();
        next();
      }
    } else if (e.key === 'ArrowUp' || e.key === 'PageUp') {
      e.preventDefault();
      scroller?.scrollTo({ top: Math.max(0, current - 1) * scroller.clientHeight, behavior: 'smooth' });
    }
  }

  const graded = $derived(items.filter((x) => x.grade !== null && x.card.type !== 'explain'));
  const correct = $derived(graded.filter((x) => (x.grade ?? 0) >= 3).length);
  const learnedNew = $derived(items.filter((x) => !x.review && x.grade !== null).length);
  const progress = $derived(items.length ? Math.min(1, items.filter((x) => x.grade !== null).length / items.length) : 0);
  const todaySessions = $derived(app.sessionsByDay[dayKey()] ?? 0);
  const canNext = $derived(items[current] ? items[current].grade !== null && current < items.length : false);
</script>

<svelte:window onkeydown={onKey} />

<div class="wrap">
  <div class="top">
    <div class="bar progress"><i style="width:{progress * 100}%"></i></div>
    <div class="row">
      <span class="chip">{course?.short}{focusName ? ` · ${focusName}` : ''}{mode === 'weak' ? ' · Schwächen' : ''}</span>
      {#if daysLeft !== null}<span class="chip count">Klausur in {daysLeft} T.</span>{/if}
      <button class="chip sum" onclick={onformulas} aria-label="Formelsammlung">∑ Formeln</button>
    </div>
  </div>

  {#if items.length === 0}
    <div class="empty">
      <div class="big">✓</div>
      <h2>Alles erledigt</h2>
      <p>Für {focusName ?? 'heute'} ist nichts fällig und es gibt keine neuen Karten mehr.</p>
      <button class="btn" onclick={onexit}>Anderes Kapitel wählen</button>
    </div>
  {:else}
    <div class="feed" bind:this={scroller} onscroll={onScroll}>
      {#each items.slice(0, shown) as it, i (it.key)}
        {#if i < items.length}
          <section class="slot">
            <CardView
              card={it.card}
              course={app.settings.course}
              review={it.review}
              onanswer={(g) => answer(i, g)}
              {onopensim}
            />
          </section>
        {/if}
      {/each}
      {#if shown > items.length}
        <section class="slot">
          <div class="summary">
            <div class="ring" style="--p:{graded.length ? correct / graded.length : 1}">
              <span>{correct}/{graded.length}</span>
            </div>
            <h2>Runde geschafft</h2>
            <p class="stats">
              {learnedNew} neu · {Math.max(1, Math.round((Date.now() - started) / 60000))} min · heute {todaySessions}/{app.settings.dailyGoal}
              Runden · Streak {streak().days} {streak().days === 1 ? 'Tag' : 'Tage'}
            </p>
            <button class="btn primary block" onclick={start}>Noch eine Runde</button>
            <button class="btn ghost block" onclick={onexit}>Für jetzt reicht's</button>
          </div>
        </section>
      {/if}
    </div>
    {#if canNext}
      <button class="next" onclick={next} aria-label="Nächste Karte">
        <span>↑</span> Weiter
      </button>
    {/if}
  {/if}
</div>

<style>
  .wrap {
    position: relative;
    height: calc(100dvh - var(--tabbar) - var(--safe-b));
  }
  .top {
    position: absolute;
    z-index: 5;
    top: 0;
    left: 0;
    right: 0;
    padding: calc(10px + var(--safe-t)) 14px 8px;
    background: linear-gradient(var(--bg) 60%, transparent);
    pointer-events: none;
  }
  .top .row {
    display: flex;
    gap: 6px;
    margin-top: 10px;
    align-items: center;
  }
  .top .row > * {
    pointer-events: auto;
  }
  .sum {
    margin-left: auto;
    color: var(--ink);
  }
  .count {
    color: var(--warm);
  }
  .progress > i {
    background: linear-gradient(90deg, var(--cold), var(--hot));
    transition: width 0.3s;
  }
  .feed {
    height: 100%;
    overflow-y: auto;
    scroll-snap-type: y mandatory;
    overscroll-behavior: contain;
    scrollbar-width: none;
  }
  .feed::-webkit-scrollbar {
    display: none;
  }
  .slot {
    height: 100%;
    scroll-snap-align: start;
    scroll-snap-stop: always;
    display: flex;
    align-items: center;
    padding: calc(74px + var(--safe-t)) 12px 70px;
  }
  .next {
    position: absolute;
    left: 50%;
    bottom: 14px;
    transform: translateX(-50%);
    padding: 11px 22px;
    border-radius: 999px;
    background: var(--ink);
    color: var(--bg);
    font-weight: 700;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
    animation: pop 0.25s ease-out;
    z-index: 6;
  }
  .next span {
    display: inline-block;
    animation: bob 1.4s infinite;
  }
  @keyframes pop {
    from {
      transform: translate(-50%, 12px);
      opacity: 0;
    }
  }
  @keyframes bob {
    50% {
      transform: translateY(-3px);
    }
  }
  .summary,
  .empty {
    width: 100%;
    max-width: 460px;
    margin: 0 auto;
    text-align: center;
    display: flex;
    flex-direction: column;
    gap: 10px;
    align-items: center;
  }
  .summary h2,
  .empty h2 {
    margin: 8px 0 0;
    font-size: 26px;
  }
  .stats,
  .empty p {
    color: var(--ink2);
    margin: 0 0 12px;
    line-height: 1.5;
  }
  .ring {
    width: 128px;
    height: 128px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    background: conic-gradient(var(--good) calc(var(--p) * 360deg), rgba(255, 255, 255, 0.08) 0);
    position: relative;
  }
  .ring::before {
    content: '';
    position: absolute;
    inset: 10px;
    border-radius: 50%;
    background: var(--bg);
  }
  .ring span {
    position: relative;
    font-size: 30px;
    font-weight: 700;
  }
  .empty {
    height: 100%;
    justify-content: center;
    padding: 20px;
  }
  .big {
    font-size: 54px;
    color: var(--good);
  }
</style>
