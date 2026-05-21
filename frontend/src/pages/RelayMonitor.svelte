<script lang="ts">
  import { api } from '../lib/api'

  let sessions = $state<any[]>([])
  let loading = $state(true)

  $effect(() => {
    api.httpGet('/api/sessions').then((data: any) => {
      sessions = data?.sessions || []
      loading = false
    }).catch(() => { loading = false })
  })
</script>

<div class="relay-monitor">
  <h1>Relay Monitor</h1>
  {#if loading}
    <p>Loading sessions...</p>
  {:else if sessions.length === 0}
    <p class="empty">No sessions yet</p>
  {:else}
    <table class="sessions-table">
      <thead>
        <tr>
          <th>Session ID</th>
          <th>Status</th>
          <th>Model</th>
          <th>Messages</th>
          <th>Started</th>
        </tr>
      </thead>
      <tbody>
        {#each sessions as session}
          <tr>
            <td class="mono">{session.session_id?.slice(0, 8)}...</td>
            <td><span class="badge" class:active={session.status === 'active'}>{session.status}</span></td>
            <td>{session.model}</td>
            <td>{session.message_count}</td>
            <td>{session.started_at}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  {/if}
</div>

<style>
  .relay-monitor { max-width: 1000px; }
  .relay-monitor h1 { font-size: 24px; margin: 0 0 24px; }
  .sessions-table { width: 100%; border-collapse: collapse; }
  .sessions-table th {
    text-align: left;
    padding: 10px 12px;
    border-bottom: 2px solid #30363d;
    color: #8b949e;
    font-size: 12px;
    text-transform: uppercase;
  }
  .sessions-table td {
    padding: 10px 12px;
    border-bottom: 1px solid #21262d;
    font-size: 13px;
  }
  .mono { font-family: monospace; color: #58a6ff; }
  .badge {
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 11px;
    background: #21262d;
    color: #8b949e;
  }
  .badge.active { background: #23863622; color: #3fb950; }
  .empty { color: #484f58; }
</style>
