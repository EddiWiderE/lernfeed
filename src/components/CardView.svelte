<script lang="ts">
  import type { Card, Grade, ChoiceCard, NumericCard } from '../lib/types';
  import { render, renderInline } from '../lib/md';
  import { courseById } from '../lib/content';

  interface Props {
    card: Card;
    course: string;
    review: boolean; // Karte wurde schon einmal gesehen
    onanswer: (g: Grade) => void; // bewertet, Karte bleibt sichtbar
    onopensim: (mode: string) => void;
  }
  let { card, course, review, onanswer, onopensim }: Props = $props();

  const base = import.meta.env.BASE_URL;
  const chapter = $derived(courseById(course)?.chapters.find((c) => c.id === card.chapter));

  const typeLabel: Record<string, string> = {
    explain: 'Kurzerklärung',
    flash: 'Merkkarte',
    mc: 'Multiple Choice',
    formula: 'Formel',
    numeric: 'Rechenhäppchen',
    sim: 'Mini-Sim',
    diagram: 'Diagramm',
  };

  let done = $state(false);
  // Merkkarte
  let revealed = $state(false);
  // Auswahl
  let picked = $state<number | null>(null);
  // Zahl
  let input = $state('');
  let usedHint = $state(false);
  let showHint = $state(false);
  let numResult = $state<'right' | 'wrong' | null>(null);
  let overridden = $state(false);

  function finish(g: Grade) {
    if (done) return;
    done = true;
    onanswer(g);
  }

  function pick(i: number) {
    if (picked !== null) return;
    picked = i;
    const c = card as ChoiceCard;
    finish(i === c.correct ? 3 : 1);
  }

  function parseNum(s: string): number {
    const t = s.trim().replace(/\s/g, '').replace(/−/g, '-');
    // deutsches Format: Punkt als Tausender, Komma als Dezimal; 1,5e3 erlaubt
    const norm = t.includes(',') ? t.replace(/\./g, '').replace(',', '.') : t;
    return Number(norm);
  }

  function check() {
    const c = card as NumericCard;
    const v = parseNum(input);
    if (!isFinite(v)) return;
    const ok = Math.abs(v - c.value) <= Math.abs(c.value) * c.tol + 1e-12;
    numResult = ok ? 'right' : 'wrong';
    finish(ok ? (usedHint ? 2 : 3) : 1);
  }

  function fmt(x: number): string {
    const a = Math.abs(x);
    const digits = a >= 1000 ? 0 : a >= 100 ? 1 : a >= 10 ? 2 : 3;
    return x.toLocaleString('de-DE', { maximumFractionDigits: digits }).replace('-', '−');
  }

  // Ergebnis korrigieren, wenn die Eingabe nur ein Tippfehler war (Feed übernimmt die letzte Bewertung)
  function override() {
    overridden = true;
    numResult = 'right';
    onanswer(3);
  }
</script>

<article class="card t-{card.type}">
  <header>
    <span class="chip type">{typeLabel[card.type]}</span>
    {#if chapter}<span class="chip">Kap. {chapter.id.slice(1).replace('-', '.')}</span>{/if}
    {#if review}<span class="chip rep">Wiederholung</span>{/if}
    {#if card.ref}<span class="ref">{card.ref}</span>{/if}
  </header>

  <div class="body">
    {#if card.type === 'explain'}
      <h2>{card.title}</h2>
      {#if card.img}<img src={base + card.img} alt="" loading="lazy" />{/if}
      <div class="rich">{@html render(card.prompt)}</div>
    {:else}
      {#if card.type === 'numeric' && card.given}
        <div class="given rich">{@html render(card.given)}</div>
      {/if}
      <div class="rich q">{@html render(card.prompt)}</div>
      {#if card.img}<img src={base + card.img} alt="" loading="lazy" />{/if}
    {/if}

    {#if card.type === 'sim'}
      <button class="btn simbtn" onclick={() => onopensim(card.sim?.mode ?? '')}>
        <span>▶</span> Simulation öffnen
      </button>
    {/if}

    {#if card.type === 'flash'}
      {#if !revealed}
        <button class="reveal" onclick={() => (revealed = true)}>Tippen zum Aufdecken</button>
      {:else}
        <div class="answer rich">{@html render(card.answer)}</div>
        {#if card.explain}<div class="explain rich">{@html render(card.explain)}</div>{/if}
        {#if !done}
          <div class="rate">
            <button class="r1" onclick={() => finish(1)}>Nochmal</button>
            <button class="r2" onclick={() => finish(2)}>Schwer</button>
            <button class="r3" onclick={() => finish(3)}>Gut</button>
            <button class="r4" onclick={() => finish(4)}>Leicht</button>
          </div>
        {/if}
      {/if}
    {/if}

    {#if card.type === 'mc' || card.type === 'formula' || card.type === 'diagram' || card.type === 'sim'}
      <div class="opts">
        {#each card.options as o, i}
          <button
            class="opt"
            class:right={picked !== null && i === card.correct}
            class:wrong={picked === i && i !== card.correct}
            class:dim={picked !== null && i !== card.correct && picked !== i}
            onclick={() => pick(i)}
          >
            <span class="k">{String.fromCharCode(65 + i)}</span><span>{@html renderInline(o)}</span>
          </button>
        {/each}
      </div>
      {#if picked !== null && card.explain}
        <div class="explain rich" class:ok={picked === card.correct}>{@html render(card.explain)}</div>
      {/if}
    {/if}

    {#if card.type === 'numeric'}
      <form
        class="num"
        onsubmit={(e) => {
          e.preventDefault();
          if (!done) check();
        }}
      >
        <input
          class="mono"
          inputmode="decimal"
          autocomplete="off"
          placeholder="Ergebnis"
          bind:value={input}
          disabled={done}
          class:right={numResult === 'right'}
          class:wrong={numResult === 'wrong'}
        />
        <span class="unit">{@html renderInline(card.unit ? `$\\mathrm{${card.unit}}$` : '')}</span>
        {#if !done}<button class="btn primary" type="submit" disabled={!input.trim()}>Prüfen</button>{/if}
      </form>
      {#if !done && card.hint}
        {#if showHint}
          <div class="hint rich">{@html render(card.hint)}</div>
        {:else}
          <button class="hintbtn" onclick={() => ((showHint = true), (usedHint = true))}>Tipp anzeigen</button>
        {/if}
      {/if}
      {#if numResult}
        <div class="solution" class:ok={numResult === 'right'}>
          <div class="res mono">
            {numResult === 'right' ? '✓ Richtig' : '✗ Lösung'}: {fmt(card.value)}
            {@html renderInline(card.unit ? `$\\,\\mathrm{${card.unit}}$` : '')}
          </div>
          {#if card.explain}<div class="rich">{@html render(card.explain)}</div>{/if}
          {#if numResult === 'wrong' && !overridden}
            <button class="hintbtn" onclick={override}>Hatte ich richtig (Tippfehler)</button>
          {/if}
        </div>
      {/if}
    {/if}

    {#if card.type === 'explain' && !done}
      <button class="btn primary block" onclick={() => finish(3)}>Verstanden</button>
    {/if}
  </div>
</article>

<style>
  .card {
    position: relative;
    width: 100%;
    max-width: 620px;
    margin: 0 auto;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: var(--radius);
    padding: 18px 18px 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    max-height: 100%;
    overflow-y: auto;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
  }
  .t-explain {
    background: linear-gradient(160deg, #1b2129 0%, #151a20 100%);
  }
  .t-numeric {
    border-color: rgba(255, 181, 71, 0.25);
  }
  .t-sim {
    border-color: rgba(79, 195, 255, 0.3);
  }
  header {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
  }
  .chip.type {
    color: var(--ink);
    background: rgba(255, 122, 69, 0.14);
    border-color: rgba(255, 122, 69, 0.35);
  }
  .t-sim .chip.type {
    background: rgba(79, 195, 255, 0.14);
    border-color: rgba(79, 195, 255, 0.4);
  }
  .t-numeric .chip.type {
    background: rgba(255, 181, 71, 0.14);
    border-color: rgba(255, 181, 71, 0.4);
  }
  .chip.rep {
    color: var(--lime);
  }
  .ref {
    margin-left: auto;
    font-size: 11.5px;
    color: var(--ink3);
  }
  .body {
    display: flex;
    flex-direction: column;
    gap: 14px;
    font-size: 17px;
    line-height: 1.45;
  }
  h2 {
    margin: 2px 0 0;
    font-size: 23px;
    letter-spacing: -0.01em;
  }
  .q {
    font-size: 18.5px;
    font-weight: 500;
  }
  img {
    width: 100%;
    border-radius: 12px;
    background: #fff;
    padding: 6px;
  }
  .given {
    font-size: 14.5px;
    color: var(--ink2);
    background: rgba(255, 255, 255, 0.04);
    border-radius: 12px;
    padding: 10px 12px;
  }
  .reveal {
    padding: 34px 12px;
    border: 1.5px dashed var(--line2);
    border-radius: 16px;
    color: var(--ink2);
    font-weight: 600;
  }
  .answer {
    background: rgba(61, 220, 151, 0.07);
    border: 1px solid rgba(61, 220, 151, 0.25);
    border-radius: 14px;
    padding: 12px 14px;
  }
  .explain {
    font-size: 15px;
    color: var(--ink2);
    border-left: 3px solid var(--bad);
    padding: 2px 0 2px 12px;
  }
  .explain.ok,
  .t-flash .explain {
    border-left-color: var(--good);
  }
  .rate {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 8px;
  }
  .rate button {
    padding: 13px 4px;
    border-radius: 12px;
    font-weight: 600;
    font-size: 14px;
    background: var(--bg2);
    border: 1px solid var(--line2);
  }
  .rate .r1 {
    color: var(--bad);
  }
  .rate .r2 {
    color: var(--warm);
  }
  .rate .r3 {
    color: var(--good);
  }
  .rate .r4 {
    color: var(--cold);
  }
  .opts {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .opt {
    display: flex;
    gap: 12px;
    align-items: center;
    text-align: left;
    padding: 12px 14px;
    border-radius: 14px;
    background: var(--bg2);
    border: 1px solid var(--line2);
    font-size: 16px;
    line-height: 1.35;
    transition: background 0.15s, border-color 0.15s, opacity 0.15s;
  }
  .opt .k {
    flex: none;
    width: 26px;
    height: 26px;
    border-radius: 8px;
    display: grid;
    place-items: center;
    font-size: 13px;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.07);
    color: var(--ink2);
  }
  .opt.right {
    background: rgba(61, 220, 151, 0.14);
    border-color: var(--good);
  }
  .opt.right .k {
    background: var(--good);
    color: #062014;
  }
  .opt.wrong {
    background: rgba(255, 92, 108, 0.14);
    border-color: var(--bad);
    animation: shake 0.3s;
  }
  .opt.dim {
    opacity: 0.45;
  }
  @keyframes shake {
    25% {
      transform: translateX(-5px);
    }
    75% {
      transform: translateX(5px);
    }
  }
  .simbtn {
    border-color: rgba(79, 195, 255, 0.5);
    color: var(--cold);
  }
  .num {
    display: flex;
    gap: 8px;
    align-items: center;
  }
  .num input {
    flex: 1;
    min-width: 0;
    padding: 13px 14px;
    border-radius: 14px;
    background: var(--bg2);
    border: 1px solid var(--line2);
    color: var(--ink);
    font-size: 18px;
    outline: none;
  }
  .num input:focus {
    border-color: var(--warm);
  }
  .num input.right {
    border-color: var(--good);
  }
  .num input.wrong {
    border-color: var(--bad);
  }
  .unit {
    color: var(--ink2);
    min-width: 0;
  }
  .hintbtn {
    align-self: flex-start;
    color: var(--warm);
    font-size: 14px;
    font-weight: 600;
    padding: 4px 0;
  }
  .hint {
    font-size: 15px;
    color: var(--warm);
  }
  .solution {
    border-left: 3px solid var(--bad);
    padding-left: 12px;
    font-size: 15px;
    color: var(--ink2);
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .solution.ok {
    border-left-color: var(--good);
  }
  .res {
    font-size: 16px;
    color: var(--ink);
    font-weight: 600;
  }
</style>
