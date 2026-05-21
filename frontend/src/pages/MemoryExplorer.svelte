<script lang="ts">
  let memories = $state<string[]>([])
  let searchQuery = $state('')
</script>

<div class="memory">
  <h1>Memory Explorer</h1>
  <div class="search-row">
    <input
      class="search-input"
      placeholder="Search memories..."
      bind:value={searchQuery}
    />
  </div>
  {#if memories.length === 0}
    <p class="empty">No memories stored yet. Ask me to remember something!</p>
  {:else}
    <div class="memory-list">
      {#each memories as memory}
        <div class="memory-card">{memory}</div>
      {/each}
    </div>
  {/if}
</div>

<style>
  .memory { max-width: 600px; }
  .memory h1 { font-size: 24px; margin: 0 0 24px; }
  .search-row { margin-bottom: 16px; }
  .search-input {
    width: 100%;
    padding: 8px 12px;
    border: 1px solid #30363d;
    border-radius: 6px;
    background: #0d1117;
    color: #c9d1d9;
    font-size: 14px;
    box-sizing: border-box;
  }
  .memory-list { display: flex; flex-direction: column; gap: 8px; }
  .memory-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 6px;
    padding: 12px 16px;
    font-size: 14px;
    color: #c9d1d9;
  }
  .empty { color: #484f58; }
</style>
