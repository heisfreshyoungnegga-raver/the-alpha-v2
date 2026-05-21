<script lang="ts">
  let enabled = $state(false)
  let app = $state('')
  let blocked = $state(false)

  function toggle() {
    enabled = !enabled
    if (enabled) {
      app = 'Puzzle Game'
    } else {
      blocked = false
    }
  }
</script>

<div class="kids-mode">
  <h1>Kids Mode</h1>
  <div class="toggle-row">
    <label for="kids-toggle">Kids Mode</label>
    <button id="kids-toggle" class="toggle-btn" class:active={enabled} onclick={toggle}>
      {enabled ? 'ON' : 'OFF'}
    </button>
  </div>
  {#if enabled}
    <div class="kids-content" style="--theme-color: #FF9800">
      <div class="kid-card">
        <div class="kid-icon">★</div>
        <p>Safe browsing mode active</p>
        <p class="kid-hint">Only approved apps and content</p>
      </div>
      <div class="restrictions">
        <h2>Restrictions</h2>
        <ul>
          <li>✓ Only approved apps</li>
          <li>✓ No system settings</li>
          <li>✓ No dangerous commands</li>
          <li>✓ Bright theme colors</li>
          <li>✓ Simple responses</li>
        </ul>
      </div>
    </div>
  {/if}
</div>

<style>
  .kids-mode { max-width: 500px; }
  .kids-mode h1 { font-size: 24px; margin: 0 0 24px; }
  .toggle-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 16px;
  }
  .toggle-row label { font-size: 14px; color: #c9d1d9; }
  .toggle-btn {
    padding: 6px 20px;
    border: 1px solid #30363d;
    border-radius: 6px;
    background: #21262d;
    color: #8b949e;
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
  }
  .toggle-btn.active { background: #d29922; color: white; border-color: #d29922; }
  .kids-content { display: flex; flex-direction: column; gap: 16px; }
  .kid-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 24px;
    text-align: center;
  }
  .kid-icon { font-size: 48px; color: #d29922; margin-bottom: 8px; }
  .kid-card p { margin: 4px 0; color: #c9d1d9; }
  .kid-hint { font-size: 12px; color: #8b949e !important; }
  .restrictions h2 { font-size: 16px; margin: 0 0 12px; color: #c9d1d9; }
  .restrictions ul { list-style: none; padding: 0; margin: 0; }
  .restrictions li {
    padding: 6px 0;
    color: #8b949e;
    font-size: 13px;
  }
</style>
