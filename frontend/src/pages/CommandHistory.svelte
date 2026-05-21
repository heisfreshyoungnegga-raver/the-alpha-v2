<script lang="ts">
  let commands = $state<string[]>([])

  $effect(() => {
    const stored = localStorage.getItem('alpha_commands')
    if (stored) commands = JSON.parse(stored)
  })
</script>

<div class="command-history">
  <h1>Command History</h1>
  {#if commands.length === 0}
    <p class="empty">No commands yet</p>
  {:else}
    <ul class="command-list">
      {#each commands as cmd, i}
        <li class="command-item">
          <span class="cmd-index">#{commands.length - i}</span>
          <span class="cmd-text">{cmd}</span>
        </li>
      {/each}
    </ul>
  {/if}
</div>

<style>
  .command-history { max-width: 600px; }
  .command-history h1 { font-size: 24px; margin: 0 0 24px; }
  .command-list { list-style: none; padding: 0; margin: 0; }
  .command-item {
    display: flex;
    gap: 12px;
    padding: 10px 12px;
    border-bottom: 1px solid #21262d;
    font-size: 14px;
  }
  .cmd-index { color: #484f58; font-family: monospace; min-width: 40px; }
  .cmd-text { color: #c9d1d9; }
  .empty { color: #484f58; }
</style>
