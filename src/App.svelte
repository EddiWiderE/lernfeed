<script lang="ts">
  import Feed from './components/Feed.svelte';
  import Kurs from './components/Kurs.svelte';
  import Labor from './components/Labor.svelte';
  import Ich from './components/Ich.svelte';
  import Sheet from './components/Sheet.svelte';
  import Formulas from './components/Formulas.svelte';
  import { courseById } from './lib/content';
  import { app } from './lib/store.svelte';

  type Tab = 'feed' | 'kurs' | 'labor' | 'ich';
  let tab = $state<Tab>('feed');
  let nonce = $state(0);
  let mode = $state<'normal' | 'weak' | 'new'>('normal');
  let formulas = $state(false);
  let sim = $state<string | null>(null);

  const course = $derived(courseById(app.settings.course));
  const base = import.meta.env.BASE_URL;
  const simName = $derived(course?.labs?.find((l) => l.id === sim)?.name ?? 'Simulation');

  function learn(m: 'normal' | 'weak' | 'new') {
    mode = m;
    nonce++;
    tab = 'feed';
  }

  // Dauerhaften Speicher anfragen, damit iOS/Safari den Lernstand nicht aufräumt
  if (navigator.storage?.persist) navigator.storage.persist().catch(() => {});
</script>

<main>
  {#if tab === 'feed'}
    <Feed
      {nonce}
      {mode}
      onformulas={() => (formulas = true)}
      onopensim={(m) => (sim = m)}
      onexit={() => (tab = 'kurs')}
    />
  {:else if tab === 'kurs'}
    <Kurs onlearn={learn} />
  {:else if tab === 'labor'}
    <Labor onopen={(m) => (sim = m)} />
  {:else}
    <Ich />
  {/if}
</main>

<nav class="tabbar">
  <button class:on={tab === 'feed'} onclick={() => (tab === 'feed' ? learn('normal') : (tab = 'feed'))}>
    <svg viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="18" rx="3" /><path d="M9 8h6M9 12h6M9 16h3" /></svg>
    <span>Feed</span>
  </button>
  <button class:on={tab === 'kurs'} onclick={() => (tab = 'kurs')}>
    <svg viewBox="0 0 24 24"><path d="M4 5h7v14H4zM13 5h7v14h-7z" /></svg>
    <span>Kurs</span>
  </button>
  <button class:on={tab === 'labor'} onclick={() => (tab = 'labor')}>
    <svg viewBox="0 0 24 24"><path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 2 3h10a2 2 0 0 0 2-3l-5-9V3" /></svg>
    <span>Labor</span>
  </button>
  <button class:on={tab === 'ich'} onclick={() => (tab = 'ich')}>
    <svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4" /><path d="M4 21c1-4 4-6 8-6s7 2 8 6" /></svg>
    <span>Ich</span>
  </button>
</nav>

{#if formulas}
  <Sheet title="Formelsammlung {course?.short ?? ''}" onclose={() => (formulas = false)}>
    <Formulas />
  </Sheet>
{/if}

{#if sim !== null}
  <Sheet title={simName} full onclose={() => (sim = null)}>
    <iframe title={simName} src="{base}{course?.labFile ?? 'labor/ttd-labor.html'}#{sim}"></iframe>
  </Sheet>
{/if}

<style>
  main {
    height: calc(100dvh - var(--tabbar) - var(--safe-b));
    overflow: hidden;
  }
  .tabbar {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    height: calc(var(--tabbar) + var(--safe-b));
    padding-bottom: var(--safe-b);
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    background: rgba(11, 13, 16, 0.92);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border-top: 1px solid var(--line);
    z-index: 20;
  }
  .tabbar button {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 3px;
    color: var(--ink3);
    font-size: 11px;
    font-weight: 600;
  }
  .tabbar svg {
    width: 24px;
    height: 24px;
    fill: none;
    stroke: currentColor;
    stroke-width: 1.8;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  .tabbar .on {
    color: var(--hot);
  }
  iframe {
    width: 100%;
    height: 100%;
    border: 0;
    display: block;
    background: #000;
  }
</style>
