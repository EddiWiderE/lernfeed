<script lang="ts">
  import { courseById } from '../lib/content';
  import { app } from '../lib/store.svelte';

  interface Props {
    onopen: (mode: string) => void;
  }
  let { onopen }: Props = $props();
  const course = $derived(courseById(app.settings.course));
</script>

<div class="page">
  <h1>Labor</h1>
  <p class="sub">Interaktive Simulationen zum Ausprobieren, wenn du ein paar Minuten am Stück hast.</p>
  {#if !course?.labs?.length}
    <p class="sub">Für dieses Fach gibt es noch keine Simulationen.</p>
  {/if}
  <div class="grid">
    {#each course?.labs ?? [] as lab, i}
      <button class="lab panel" onclick={() => onopen(lab.id)} style="--h:{(i * 37) % 360}">
        <span class="n mono">{String(i + 1).padStart(2, '0')}</span>
        <span class="name">{lab.name}</span>
        <span class="ref">{lab.ref}</span>
      </button>
    {/each}
  </div>
</div>

<style>
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    gap: 10px;
  }
  .lab {
    text-align: left;
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin: 0;
    min-height: 120px;
    background: linear-gradient(150deg, rgba(79, 195, 255, 0.1), rgba(255, 122, 69, 0.08)), var(--card);
  }
  .n {
    color: var(--cold);
    font-size: 12px;
  }
  .name {
    font-weight: 600;
    font-size: 16px;
  }
  .ref {
    margin-top: auto;
    font-size: 12px;
    color: var(--ink3);
  }
</style>
