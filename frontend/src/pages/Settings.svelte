<script lang="ts">
  import { api } from '../lib/api'

  let settings = $state<any>(null)
  let saving = $state(false)

  $effect(() => {
    api.httpGet('/api/config').then((data: any) => {
      settings = data
    }).catch(() => {})
  })
</script>

<div class="settings">
  <h1>Settings</h1>
  {#if settings}
    <div class="settings-section">
      <h2>Voice</h2>
      <div class="setting-row">
        <label for="wake-word">Wake Word</label>
        <input id="wake-word" type="text" value={settings.voice?.wake_word || 'hey_alpha'} disabled />
      </div>
      <div class="setting-row">
        <label for="stt-model">STT Model</label>
        <input id="stt-model" type="text" value={settings.voice?.stt_model || ''} disabled />
      </div>
      <div class="setting-row">
        <label for="tts-model">TTS Model</label>
        <input id="tts-model" type="text" value={settings.voice?.tts_model || ''} disabled />
      </div>
    </div>

    <div class="settings-section">
      <h2>LLM</h2>
      <div class="setting-row">
        <label for="default-provider">Default Provider</label>
        <input id="default-provider" type="text" value={settings.llm?.default_provider || 'ollama'} disabled />
      </div>
      <div class="setting-row">
        <label for="default-model">Default Model</label>
        <input id="default-model" type="text" value={settings.llm?.default_model || ''} disabled />
      </div>
    </div>

    <div class="settings-section">
      <h2>Security</h2>
      <div class="setting-row">
        <label for="vault-algo">Vault Algorithm</label>
        <input id="vault-algo" type="text" value={settings.security?.vault?.algorithm || ''} disabled />
      </div>
      <div class="setting-row">
        <label for="auth-threshold">Voice Auth Threshold</label>
        <input id="auth-threshold" type="text" value={settings.security?.identity?.voice_auth_threshold || ''} disabled />
      </div>
    </div>
  {:else}
    <p class="loading">Loading settings...</p>
  {/if}
</div>

<style>
  .settings { max-width: 600px; }
  .settings h1 { font-size: 24px; margin: 0 0 24px; }
  .settings-section {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 16px;
  }
  .settings-section h2 {
    font-size: 16px;
    margin: 0 0 16px;
    color: #c9d1d9;
  }
  .setting-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 8px 0;
    border-bottom: 1px solid #21262d;
  }
  .setting-row:last-child { border-bottom: none; }
  .setting-row label { font-size: 13px; color: #8b949e; }
  .setting-row input {
    background: #0d1117;
    border: 1px solid #30363d;
    border-radius: 4px;
    padding: 6px 10px;
    color: #c9d1d9;
    font-size: 13px;
    width: 200px;
  }
  .loading { color: #8b949e; }
</style>
