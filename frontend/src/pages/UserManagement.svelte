<script lang="ts">
  let users = $state<Array<{name: string, tier: string, enrolled: boolean}>>([
    { name: 'Default User', tier: 'ADMIN', enrolled: true },
  ])
</script>

<div class="users">
  <h1>User Management</h1>
  <table class="users-table">
    <thead>
      <tr>
        <th>Name</th>
        <th>Tier</th>
        <th>Voice Enrolled</th>
        <th>Actions</th>
      </tr>
    </thead>
    <tbody>
      {#each users as user}
        <tr>
          <td>{user.name}</td>
          <td><span class="tier-badge">{user.tier}</span></td>
          <td>{user.enrolled ? 'Yes' : 'No'}</td>
          <td>
            <button class="action-btn">Edit</button>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<style>
  .users { max-width: 800px; }
  .users h1 { font-size: 24px; margin: 0 0 24px; }
  .users-table { width: 100%; border-collapse: collapse; }
  .users-table th {
    text-align: left;
    padding: 10px 12px;
    border-bottom: 2px solid #30363d;
    color: #8b949e;
    font-size: 12px;
    text-transform: uppercase;
  }
  .users-table td {
    padding: 10px 12px;
    border-bottom: 1px solid #21262d;
    font-size: 13px;
  }
  .tier-badge {
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 11px;
    background: #1f6feb22;
    color: #58a6ff;
  }
  .action-btn {
    padding: 4px 12px;
    border: 1px solid #30363d;
    border-radius: 4px;
    background: #21262d;
    color: #c9d1d9;
    cursor: pointer;
    font-size: 12px;
  }
</style>
