<script lang="ts">
  import { api } from '../lib/api'

  let lockdownActive = $state(false)
  let failureCount = $state(0)

  $effect(() => {
    api.httpGet('/api/state').then((data: any) => {
    }).catch(() => {})
  })
</script>

<div class="security">
  <h1>Security Console</h1>
  <div class="cards">
    <div class="security-card">
      <h2>Lockdown Status</h2>
      <p class={lockdownActive ? 'danger' : 'safe'}>
        {lockdownActive ? 'LOCKDOWN ACTIVE' : 'System Secure'}
      </p>
      <p>Failed attempts: {failureCount}</p>
    </div>
    <div class="security-card">
      <h2>Vault</h2>
      <p class="safe">AES-256-GCM Encrypted</p>
      <p>Auto-lock: 15 minutes</p>
    </div>
    <div class="security-card">
      <h2>Anti-Spoofing</h2>
      <p>Status: Disabled</p>
      <p>AASIST model not loaded</p>
    </div>
    <div class="security-card">
      <h2>Rate Limiting</h2>
      <p>30 commands/minute</p>
      <p>200 commands/hour</p>
    </div>
  </div>
</div>

<style>
  .security { max-width: 900px; }
  .security h1 { font-size: 24px; margin: 0 0 24px; }
  .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 16px; }
  .security-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 20px;
  }
  .security-card h2 { font-size: 14px; margin: 0 0 12px; color: #8b949e; }
  .security-card p { margin: 4px 0; font-size: 13px; color: #c9d1d9; }
  .safe { color: #3fb950; }
  .danger { color: #da3633; font-weight: 600; }
</style>
