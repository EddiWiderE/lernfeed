<script lang="ts">
  import { courses, courseById } from '../lib/content';
  import { chapterStats, weakCards } from '../lib/scheduler';
  import { app, save } from '../lib/store.svelte';

  interface Props {
    onlearn: (mode: 'normal' | 'weak' | 'new') => void;
  }
  let { onlearn }: Props = $props();

  const course = $derived(courseById(app.settings.course));
  const total = $derived(chapterStats(app.settings.course));
  const weak = $derived(weakCards(app.settings.course).length);

  function focus(ch: string | null, mode: 'normal' | 'new' = 'normal') {
    app.settings.focusChapter = ch;
    save();
    onlearn(mode);
  }
</script>

<div class="page">
  {#if courses.length > 1}
    <div class="switch">
      {#each courses as c}
        <button
          class="chip"
          class:on={c.id === app.settings.course}
          onclick={() => ((app.settings.course = c.id), (app.settings.focusChapter = null), save())}>{c.short}</button
        >
      {/each}
    </div>
  {/if}
  <h1>{course?.title}</h1>
  <p class="sub">
    {total.seen} von {total.total} Karten gesehen · {total.mastered} sicher · {total.due} fällig
  </p>

  <div class="plan panel" class:active={app.settings.focusChapter === null}>
    <div>
      <strong>Nachholplan</strong>
      <p>Alle Kapitel der Reihe nach, Wiederholungen zuerst. Empfohlen.</p>
    </div>
    <button class="btn primary" onclick={() => focus(null)}>Lernen</button>
  </div>

  <div class="plan panel">
    <div>
      <strong>Schwächen</strong>
      <p>{weak ? `${weak} Karten mit Fehlern oder kurz vor dem Vergessen` : 'Noch keine Schwächen erkannt'}</p>
    </div>
    <button class="btn" disabled={!weak} onclick={() => onlearn('weak')}>Üben</button>
  </div>

  <h2>Kapitel</h2>
  {#each course?.chapters ?? [] as ch}
    {@const s = chapterStats(app.settings.course, ch.id)}
    <div class="chap panel" class:active={app.settings.focusChapter === ch.id}>
      <div class="head">
        <div>
          <div class="name">{ch.title}</div>
          <div class="meta">{ch.lectures} · {s.total} Karten{s.due ? ` · ${s.due} fällig` : ''}</div>
        </div>
        <button class="btn small" onclick={() => focus(ch.id, s.seen < s.total ? 'normal' : 'normal')}>
          {s.seen === 0 ? 'Starten' : 'Weiter'}
        </button>
      </div>
      <div class="bar">
        <i style="width:{s.total ? (s.mastered / s.total) * 100 : 0}%;background:var(--good)"></i>
        <i style="width:{s.total ? ((s.seen - s.mastered) / s.total) * 100 : 0}%;background:var(--cold)"></i>
      </div>
    </div>
  {/each}
  <p class="legend"><i style="background:var(--good)"></i> sicher (Intervall ≥ 7 Tage) <i style="background:var(--cold)"></i> gesehen</p>
</div>

<style>
  h2 {
    font-size: 15px;
    color: var(--ink2);
    margin: 22px 0 10px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }
  .switch {
    display: flex;
    gap: 6px;
    margin-bottom: 8px;
  }
  .switch .on {
    color: var(--ink);
    border-color: var(--hot);
  }
  .plan {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .plan p {
    margin: 3px 0 0;
    color: var(--ink2);
    font-size: 13.5px;
  }
  .plan > div {
    flex: 1;
  }
  .active {
    border-color: rgba(255, 122, 69, 0.55);
  }
  .chap .head {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 12px;
  }
  .chap .head > div {
    flex: 1;
  }
  .name {
    font-weight: 600;
  }
  .meta {
    font-size: 12.5px;
    color: var(--ink3);
    margin-top: 2px;
  }
  .btn.small {
    padding: 9px 14px;
    font-size: 14px;
  }
  .btn:disabled {
    opacity: 0.4;
  }
  .legend {
    font-size: 12px;
    color: var(--ink3);
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .legend i {
    width: 10px;
    height: 10px;
    border-radius: 3px;
    display: inline-block;
    margin-left: 8px;
  }
</style>
