<script lang="ts">
  import { formulasByCourse, courseById } from '../lib/content';
  import { render, renderInline } from '../lib/md';
  import { app } from '../lib/store.svelte';

  let q = $state('');
  const course = $derived(courseById(app.settings.course));
  const list = $derived(formulasByCourse[app.settings.course] ?? []);
  const filtered = $derived(
    q.trim()
      ? list.filter((f) => (f.title + ' ' + (f.note ?? '') + ' ' + f.tex).toLowerCase().includes(q.trim().toLowerCase()))
      : list,
  );
</script>

<div class="f">
  <input placeholder="Suchen, z. B. Isentrope, Exergie …" bind:value={q} />
  {#each course?.chapters ?? [] as ch}
    {@const items = filtered.filter((f) => f.chapter === ch.id)}
    {#if items.length}
      <h3>{ch.title}</h3>
      {#each items as f}
        <div class="item">
          <div class="t">{f.title}</div>
          <div class="tex">{@html render(`$$${f.tex}$$`)}</div>
          {#if f.note}<div class="note">{@html renderInline(f.note)}</div>{/if}
        </div>
      {/each}
    {/if}
  {/each}
  <p class="foot">Kurzfassung nach der Schreibweise der TTD-Formelsammlung. In der Klausur gilt die offizielle Formelsammlung des Fachgebiets.</p>
</div>

<style>
  .f {
    padding: 12px 16px 30px;
  }
  input {
    width: 100%;
    padding: 11px 14px;
    border-radius: 12px;
    background: var(--card);
    border: 1px solid var(--line2);
    color: var(--ink);
    outline: none;
    margin-bottom: 6px;
  }
  h3 {
    font-size: 13px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--hot);
    margin: 18px 0 8px;
  }
  .item {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 10px 12px;
    margin-bottom: 8px;
  }
  .t {
    font-size: 13px;
    font-weight: 600;
    color: var(--ink2);
  }
  .note {
    font-size: 13px;
    color: var(--ink3);
  }
  .foot {
    font-size: 12px;
    color: var(--ink3);
    margin-top: 20px;
  }
</style>
