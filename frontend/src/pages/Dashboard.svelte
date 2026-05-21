<script lang="ts">
  import { api } from '../lib/api'
  import { getVoiceState } from '../lib/stores/voice'

  const voice = getVoiceState()
  let stats = $state({ sessions: 0, commands: 0, uptime: '0h' })
  let health = $state<null | { overall: number; llm: number; voice: number; automation: number; status: string }>(null)

  $effect(() => {
    api.httpGet('/api/state').then((data: any) => {
      if (data) {
        stats = { sessions: data.session_count || 0, commands: data.command_count || 0, uptime: '0h' }
      }
    }).catch(() => {})
    api.httpGet('/api/health-score').then((data: any) => {
      if (data) health = data
    }).catch(() => {})
  })

  function gaugeColor(score: number): string {
    if (score >= 80) return '#3fb950'
    if (score >= 50) return '#d29922'
    return '#da3633'
  }
</script>

<div class="dashboard">
  <h1 class="dashboard-title">Dashboard</h1>

  {#if health}
    <div class="health-section">
      <h2>System Health</h2>
      <div class="health-status" style="color: {gaugeColor(health.overall)}">
        {health.status.toUpperCase()} — {health.overall}%
      </div>
      <div class="gauge-grid">
        <div class="gauge">
          <svg viewBox="0 0 120 120" class="gauge-svg">
            <circle cx="60" cy="60" r="54" fill="none" stroke="#21262d" stroke-width="8" />
            <circle cx="60" cy="60" r="54" fill="none" stroke={gaugeColor(health.llm)} stroke-width="8"
              stroke-dasharray="339.292" stroke-dashoffset={339.292 - (339.292 * health.llm / 100)}
              transform="rotate(-90 60 60)" stroke-linecap="round" />
            <text x="60" y="60" text-anchor="middle" dominant-baseline="central" fill="#c9d1d9" font-size="16" font-weight="700">{health.llm}</text>
            <text x="60" y="78" text-anchor="middle" fill="#8b949e" font-size="9">LLM</text>
          </svg>
        </div>
        <div class="gauge">
          <svg viewBox="0 0 120 120" class="gauge-svg">
            <circle cx="60" cy="60" r="54" fill="none" stroke="#21262d" stroke-width="8" />
            <circle cx="60" cy="60" r="54" fill="none" stroke={gaugeColor(health.voice)} stroke-width="8"
              stroke-dasharray="339.292" stroke-dashoffset={339.292 - (339.292 * health.voice / 100)}
              transform="rotate(-90 60 60)" stroke-linecap="round" />
            <text x="60" y="60" text-anchor="middle" dominant-baseline="central" fill="#c9d1d9" font-size="16" font-weight="700">{health.voice}</text>
            <text x="60" y="78" text-anchor="middle" fill="#8b949e" font-size="9">Voice</text>
          </svg>
        </div>
        <div class="gauge">
          <svg viewBox="0 0 120 120" class="gauge-svg">
            <circle cx="60" cy="60" r="54" fill="none" stroke="#21262d" stroke-width="8" />
            <circle cx="60" cy="60" r="54" fill="none" stroke={gaugeColor(health.automation)} stroke-width="8"
              stroke-dasharray="339.292" stroke-dashoffset={339.292 - (339.292 * health.automation / 100)}
              transform="rotate(-90 60 60)" stroke-linecap="round" />
            <text x="60" y="60" text-anchor="middle" dominant-baseline="central" fill="#c9d1d9" font-size="16" font-weight="700">{health.automation}</text>
            <text x="60" y="78" text-anchor="middle" fill="#8b949e" font-size="9">Auto</text>
          </svg>
        </div>
      </div>
    </div>
  {/if}

  <div class="stats-grid">
    <div class="stat-card">
      <span class="stat-value">{stats.sessions}</span>
      <span class="stat-label">Sessions</span>
    </div>
    <div class="stat-card">
      <span class="stat-value">{stats.commands}</span>
      <span class="stat-label">Commands</span>
    </div>
    <div class="stat-card">
      <span class="stat-value">{stats.uptime}</span>
      <span class="stat-label">Uptime</span>
    </div>
  </div>

  <div class="status-section">
    <h2>Voice Status</h2>
    <p>State: {voice.state}</p>
  </div>
</div>

<style>
  .dashboard { max-width: 800px; }
  .dashboard-title { font-size: 24px; font-weight: 600; margin: 0 0 24px; }
  .health-section { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; margin-bottom: 24px; }
  .health-section h2 { font-size: 16px; margin: 0 0 12px; color: #c9d1d9; }
  .health-status { font-size: 28px; font-weight: 700; text-align: center; margin-bottom: 16px; }
  .gauge-grid { display: flex; gap: 16px; justify-content: center; }
  .gauge { width: 110px; }
  .gauge-svg { width: 100%; height: auto; }
  .stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 32px; }
  .stat-card { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; display: flex; flex-direction: column; gap: 4px; }
  .stat-value { font-size: 28px; font-weight: 700; color: #58a6ff; }
  .stat-label { font-size: 13px; color: #8b949e; }
  .status-section { background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px; }
  .status-section h2 { font-size: 16px; margin: 0 0 12px; color: #c9d1d9; }
  .status-section p { color: #8b949e; margin: 0; }
</style>
