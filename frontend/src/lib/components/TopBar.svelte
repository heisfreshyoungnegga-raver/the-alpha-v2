<script lang="ts">
  import { api } from '../api'

  let status = $state('connecting')

  $effect(() => {
    api.on('pong', () => { status = 'connected' })
    api.on('state', (data: any) => {
      if (data?.running) status = 'running'
    })
    api.connect()
    return () => api.disconnect()
  })
</script>

<header class="topbar">
  <div class="topbar-left">
    <span class="status-dot" class:connected={status === 'connected' || status === 'running'}></span>
    <span class="status-text">Status: {status}</span>
  </div>
  <div class="topbar-center">
    <input
      class="command-input"
      placeholder="Type a command..."
      onkeydown={(e) => {
        if (e.key === 'Enter') {
          api.send('command', { text: (e.target as HTMLInputElement).value })
          ;(e.target as HTMLInputElement).value = ''
        }
      }}
    />
  </div>
  <div class="topbar-right">
    <span class="version">v2.0.0</span>
  </div>
</header>

<style>
  .topbar {
    height: 48px;
    background: #161b22;
    border-bottom: 1px solid #30363d;
    display: flex;
    align-items: center;
    padding: 0 16px;
    gap: 16px;
  }

  .topbar-left {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 140px;
  }

  .status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #da3633;
  }

  .status-dot.connected {
    background: #3fb950;
  }

  .status-text {
    font-size: 12px;
    color: #8b949e;
  }

  .topbar-center {
    flex: 1;
    display: flex;
    justify-content: center;
  }

  .command-input {
    width: 100%;
    max-width: 500px;
    padding: 8px 16px;
    border: 1px solid #30363d;
    border-radius: 6px;
    background: #0d1117;
    color: #c9d1d9;
    font-size: 14px;
    outline: none;
  }

  .command-input:focus {
    border-color: #58a6ff;
  }

  .topbar-right {
    min-width: 80px;
    text-align: right;
  }

  .version {
    font-size: 12px;
    color: #484f58;
  }
</style>
