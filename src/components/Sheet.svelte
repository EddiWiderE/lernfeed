<script lang="ts">
  import type { Snippet } from 'svelte';
  interface Props {
    title: string;
    onclose: () => void;
    children: Snippet;
    full?: boolean;
  }
  let { title, onclose, children, full = false }: Props = $props();
</script>

<svelte:window onkeydown={(e) => e.key === 'Escape' && onclose()} />

<div class="backdrop" role="presentation" onclick={onclose}></div>
<div class="sheet" class:full role="dialog" aria-label={title}>
  <div class="head">
    <strong>{title}</strong>
    <button class="close" onclick={onclose} aria-label="Schließen">✕</button>
  </div>
  <div class="content">{@render children()}</div>
</div>

<style>
  .backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
    z-index: 40;
    animation: fade 0.2s;
  }
  .sheet {
    position: fixed;
    z-index: 41;
    left: 0;
    right: 0;
    bottom: 0;
    height: 86dvh;
    max-width: 900px;
    margin: 0 auto;
    background: var(--bg2);
    border: 1px solid var(--line2);
    border-bottom: 0;
    border-radius: 24px 24px 0 0;
    display: flex;
    flex-direction: column;
    animation: up 0.25s cubic-bezier(0.2, 0.9, 0.3, 1);
    padding-bottom: var(--safe-b);
  }
  .sheet.full {
    height: calc(100dvh - var(--safe-t) - 8px);
  }
  .head {
    display: flex;
    align-items: center;
    padding: 14px 16px 10px;
    border-bottom: 1px solid var(--line);
  }
  .close {
    margin-left: auto;
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.08);
  }
  .content {
    flex: 1;
    overflow: auto;
    min-height: 0;
  }
  @keyframes up {
    from {
      transform: translateY(40%);
      opacity: 0;
    }
  }
  @keyframes fade {
    from {
      opacity: 0;
    }
  }
</style>
