<script lang="ts">
  const providers = [
    { name: 'Ollama', status: 'connected', models: ['llama3.2:3b', 'llama3.2:1b', 'qwen2.5:7b'] },
    { name: 'OpenAI', status: 'disconnected', models: ['gpt-4o-mini', 'gpt-4o'] },
    { name: 'Anthropic', status: 'disconnected', models: ['claude-3-haiku', 'claude-sonnet-4'] },
  ]
</script>

<div class="providers">
  <h1>Provider Hub</h1>
  <div class="provider-grid">
    {#each providers as provider}
      <div class="provider-card">
        <div class="provider-header">
          <h2>{provider.name}</h2>
          <span class="status-badge" class:connected={provider.status === 'connected'}>
            {provider.status}
          </span>
        </div>
        <div class="provider-models">
          <h3>Models</h3>
          <ul>
            {#each provider.models as model}
              <li>{model}</li>
            {/each}
          </ul>
        </div>
        <button class="config-btn" disabled={provider.status === 'connected'}>
          {provider.status === 'connected' ? 'Connected' : 'Configure'}
        </button>
      </div>
    {/each}
  </div>
</div>

<style>
  .providers { max-width: 900px; }
  .providers h1 { font-size: 24px; margin: 0 0 24px; }
  .provider-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
  .provider-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 20px;
  }
  .provider-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
  }
  .provider-header h2 { font-size: 16px; margin: 0; }
  .status-badge {
    padding: 2px 10px;
    border-radius: 12px;
    font-size: 11px;
    background: #21262d;
    color: #8b949e;
  }
  .status-badge.connected { background: #23863622; color: #3fb950; }
  .provider-models h3 { font-size: 12px; color: #8b949e; margin: 0 0 8px; text-transform: uppercase; }
  .provider-models ul { list-style: none; padding: 0; margin: 0 0 16px; }
  .provider-models li {
    padding: 4px 0;
    font-size: 13px;
    color: #c9d1d9;
    font-family: monospace;
  }
  .config-btn {
    width: 100%;
    padding: 8px;
    border: 1px solid #30363d;
    border-radius: 6px;
    background: #21262d;
    color: #c9d1d9;
    cursor: pointer;
    font-size: 13px;
  }
  .config-btn:disabled { opacity: 0.5; cursor: not-allowed; }
</style>
