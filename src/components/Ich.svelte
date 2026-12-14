<script lang="ts">
  import { app, save, streak, dayKey, exportJson, importJson, resetAll } from '../lib/store.svelte';
  import { chapterStats, reviewsToday } from '../lib/scheduler';
  import { courseById } from '../lib/content';

  const course = $derived(courseById(app.settings.course));
  const s = $derived(streak());
  const today = $derived(app.sessionsByDay[dayKey()] ?? 0);
  const total = $derived(chapterStats(app.settings.course));
  const daysLeft = $derived(
    course?.exam ? Math.max(0, Math.ceil((Date.parse(course.exam) - Date.now()) / 864e5)) : null,
  );
  // Letzte 14 Tage als Mini-Kalender
  const days = $derived(
    Array.from({ length: 14 }, (_, i) => {
      const d = new Date();
      d.setDate(d.getDate() - (13 - i));
      return { k: dayKey(d), n: app.sessionsByDay[dayKey(d)] ?? 0, wd: 'SMDMDFS'[d.getDay()] };
    }),
  );
  // Prognose: Tage bis alle Karten einmal gesehen sind
  const perDay = $derived(app.settings.newPerSession * app.settings.dailyGoal);
  const daysToAll = $derived(perDay ? Math.ceil((total.total - total.seen) / perDay) : 0);

  let msg = $state('');
  let fileInput: HTMLInputElement | undefined = $state();

  function doExport() {
    const blob = new Blob([exportJson()], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `lernfeed-backup-${dayKey()}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  }
  async function doImport(e: Event) {
    const f = (e.target as HTMLInputElement).files?.[0];
    if (!f) return;
    msg = importJson(await f.text()) ? 'Lernstand importiert.' : 'Datei nicht lesbar.';
  }
  function doReset() {
    if (confirmReset) {
      resetAll();
      confirmReset = false;
      msg = 'Lernstand gelöscht.';
    } else confirmReset = true;
  }
  let confirmReset = $state(false);
  const set = <K extends keyof typeof app.settings>(k: K, v: (typeof app.settings)[K]) => {
    app.settings[k] = v;
    save();
  };
</script>

<div class="page">
  <h1>Ich</h1>
  <div class="hero">
    <div class="tile">
      <div class="v">{s.days}<span>🔥</span></div>
      <div class="l">Tage Streak{s.today ? '' : ' · heute noch offen'}</div>
    </div>
    <div class="tile">
      <div class="v">{today}<span>/{app.settings.dailyGoal}</span></div>
      <div class="l">Runden heute · {reviewsToday()} Karten</div>
    </div>
    {#if daysLeft !== null}
      <div class="tile">
        <div class="v">{daysLeft}</div>
        <div class="l">Tage bis zur Klausur {course?.short}</div>
      </div>
    {/if}
  </div>

  <div class="panel">
    <div class="cal">
      {#each days as d}
        <div class="day" class:done={d.n >= app.settings.dailyGoal} class:some={d.n > 0} title={d.k}>
          <span>{d.wd}</span>
        </div>
      {/each}
    </div>
    <p class="hint">
      {total.seen}/{total.total} Karten gesehen. Bei {perDay} neuen Karten pro Tag hast du in etwa {daysToAll}
      {daysToAll === 1 ? 'Tag' : 'Tagen'} alles einmal durch. Pro Woche überbrückt ein Joker einen verpassten Tag.
    </p>
  </div>

  <h2>Einstellungen</h2>
  <div class="panel set">
    <label
      >Karten pro Runde
      <span class="seg">
        {#each [10, 15, 20] as n}<button class:on={app.settings.sessionSize === n} onclick={() => set('sessionSize', n)}>{n}</button>{/each}
      </span>
    </label>
    <label
      >Neue Karten pro Runde
      <span class="seg">
        {#each [3, 5, 8] as n}<button class:on={app.settings.newPerSession === n} onclick={() => set('newPerSession', n)}>{n}</button>{/each}
      </span>
    </label>
    <label
      >Tagesziel (Runden)
      <span class="seg">
        {#each [2, 3, 5] as n}<button class:on={app.settings.dailyGoal === n} onclick={() => set('dailyGoal', n)}>{n}</button>{/each}
      </span>
    </label>
  </div>

  <h2>Statt Social Media</h2>
  <div class="panel howto">
    <p><strong>iPhone:</strong> Kurzbefehle → Automation → „App“ → Instagram/TikTok auswählen, „Wird geöffnet“ → Aktion „URL öffnen“ mit der Adresse dieser App. Dann landest du beim Öffnen von Instagram zuerst hier.</p>
    <p><strong>Installieren:</strong> In Safari auf Teilen → „Zum Home-Bildschirm“. Auf dem Mac in Safari: Ablage → „Zum Dock hinzufügen“. Danach läuft die App im Vollbild und offline.</p>
  </div>

  <h2>Daten</h2>
  <div class="panel data">
    <p class="hint">Dein Lernstand liegt nur auf diesem Gerät. Sichere ihn ab und zu als Datei.</p>
    <div class="row">
      <button class="btn" onclick={doExport}>Sichern</button>
      <button class="btn" onclick={() => fileInput?.click()}>Wiederherstellen</button>
      <input type="file" accept="application/json" bind:this={fileInput} onchange={doImport} hidden />
      <button class="btn ghost danger" onclick={doReset}>{confirmReset ? 'Wirklich löschen?' : 'Zurücksetzen'}</button>
    </div>
    {#if msg}<p class="hint">{msg}</p>{/if}
  </div>
  <p class="ver">Lernfeed · Inhalte TTD I nach der Zusammenfassung V1–V13 und den Übungen</p>
</div>

<style>
  h2 {
    font-size: 15px;
    color: var(--ink2);
    margin: 22px 0 10px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }
  .hero {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
    gap: 10px;
    margin: 14px 0 12px;
  }
  .tile {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 14px;
  }
  .v {
    font-size: 34px;
    font-weight: 700;
    letter-spacing: -0.02em;
  }
  .v span {
    font-size: 18px;
    color: var(--ink3);
    margin-left: 2px;
  }
  .l {
    font-size: 12.5px;
    color: var(--ink2);
  }
  .cal {
    display: grid;
    grid-template-columns: repeat(14, 1fr);
    gap: 4px;
  }
  .day {
    aspect-ratio: 1;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.05);
    display: grid;
    place-items: center;
    font-size: 10px;
    color: var(--ink3);
  }
  .day.some {
    background: rgba(255, 122, 69, 0.35);
    color: var(--ink);
  }
  .day.done {
    background: var(--hot);
    color: #1a0d06;
  }
  .hint {
    font-size: 13px;
    color: var(--ink2);
    margin: 12px 0 0;
    line-height: 1.5;
  }
  .set label {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 0;
    font-size: 15px;
  }
  .seg {
    display: inline-flex;
    background: var(--bg2);
    border-radius: 10px;
    padding: 3px;
    border: 1px solid var(--line);
  }
  .seg button {
    padding: 6px 12px;
    border-radius: 8px;
    font-weight: 600;
    color: var(--ink2);
  }
  .seg button.on {
    background: var(--hot);
    color: #1a0d06;
  }
  .howto p {
    font-size: 14px;
    line-height: 1.5;
    color: var(--ink2);
    margin: 0 0 8px;
  }
  .row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-top: 10px;
  }
  .danger {
    color: var(--bad);
  }
  .data .hint {
    margin: 0;
  }
  .ver {
    font-size: 12px;
    color: var(--ink3);
    text-align: center;
    margin-top: 24px;
  }
</style>
