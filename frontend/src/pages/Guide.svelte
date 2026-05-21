<script lang="ts">
  import { api } from '../lib/api'

  let currentStep = $state(0)
  let totalSteps = $state(0)
  let instruction = $state('')
  let running = $state(false)
  let appName = $state('')
  let task = $state('')
  let pulseActive = $state(false)
  let stepResults = $state<string[]>([])

  function triggerPulse() {
    pulseActive = true
    setTimeout(() => pulseActive = false, 1500)
  }

  async function startGuide() {
    const res: any = await api.httpPost('/api/guide/start', { app_name: appName, task })
    if (res.current_step !== undefined) {
      running = true
      currentStep = res.current_step
      totalSteps = res.total_steps
      instruction = `Guide started for ${appName}`
      triggerPulse()
      const r: any = await api.httpPost('/api/guide/next', {})
      if (r?.instruction) instruction = r.instruction
      currentStep = r?.current_step ?? 1
      stepResults = []
    }
  }

  async function nextStep() {
    const res: any = await api.httpPost('/api/guide/next', {})
    if (res?.instruction) instruction = res.instruction
    if (res?.current_step !== undefined) currentStep = res.current_step
    if (res?.finished) {
      instruction = 'Guide complete!'
      stepResults = [...stepResults, '✅ Finished']
    }
    triggerPulse()
  }

  async function prevStep() {
    const res: any = await api.httpPost('/api/guide/prev', {})
    if (res?.instruction) instruction = res.instruction
    if (res?.current_step !== undefined) currentStep = res.current_step
    triggerPulse()
  }

  async function stopGuide() {
    await api.httpPost('/api/guide/stop', {})
    running = false
    currentStep = 0
    instruction = ''
    pulseActive = false
    stepResults = []
  }
</script>

<div class="guide">
  <h1>Alpha Guide</h1>
  <p class="subtitle">Step-by-step AI-guided desktop automation</p>

  {#if !running}
    <div class="start-section">
      <div class="input-row">
        <input class="form-input" placeholder="App name (e.g., notepad)" bind:value={appName} />
        <input class="form-input" placeholder="Task (e.g., save)" bind:value={task} />
        <button class="btn btn-primary" onclick={startGuide} disabled={!appName || !task}>
          Start Guide
        </button>
      </div>
      <div class="examples">
        <p>Try: <code>notepad / save</code>, <code>chrome / search</code></p>
      </div>
    </div>
  {:else}
    <div class="guide-active">
      <div class="pulse-ring-container">
        <div class="pulse-ring" class:active={pulseActive}>
          <div class="pulse-inner"></div>
        </div>
      </div>

      <div class="step-indicator">Step {currentStep} of {totalSteps}</div>
      <div class="instruction-card">
        <p>{instruction}</p>
      </div>

      <div class="guide-actions">
        <button class="btn" onclick={prevStep} disabled={currentStep <= 1}>Previous</button>
        <button class="btn btn-primary" onclick={nextStep} disabled={currentStep >= totalSteps}>Next</button>
        <button class="btn btn-danger" onclick={stopGuide}>Stop</button>
      </div>

      <div class="progress-bar">
        <div class="progress-fill" style="width: {(currentStep / totalSteps) * 100}%"></div>
      </div>

      {#if stepResults.length > 0}
        <div class="results">
          {#each stepResults as result}
            <p class="result-item">{result}</p>
          {/each}
        </div>
      {/if}
    </div>
  {/if}
</div>

<style>
  .guide { max-width: 600px; }
  .guide h1 { font-size: 24px; margin: 0 0 4px; }
  .subtitle { color: #8b949e; margin: 0 0 24px; font-size: 13px; }
  .start-section p { color: #8b949e; margin-bottom: 16px; }
  .input-row { display: flex; gap: 8px; }
  .form-input {
    flex: 1;
    padding: 8px 12px;
    border: 1px solid #30363d;
    border-radius: 6px;
    background: #0d1117;
    color: #c9d1d9;
    font-size: 14px;
  }
  .form-input:focus { outline: none; border-color: #58a6ff; }
  .examples { margin-top: 12px; }
  .examples code { background: #161b22; padding: 2px 6px; border-radius: 4px; font-size: 12px; color: #8b949e; }
  .btn {
    padding: 8px 16px;
    border: 1px solid #30363d;
    border-radius: 6px;
    background: #21262d;
    color: #c9d1d9;
    cursor: pointer;
    font-size: 13px;
  }
  .btn-primary { background: #238636; border-color: #238636; color: white; }
  .btn-danger { background: #da3633; border-color: #da3633; color: white; }
  .btn:disabled { opacity: 0.5; cursor: not-allowed; }
  .guide-active { display: flex; flex-direction: column; gap: 16px; align-items: center; }
  .step-indicator { font-size: 13px; color: #8b949e; }
  .instruction-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 24px;
    width: 100%;
    text-align: center;
  }
  .instruction-card p { font-size: 18px; margin: 0; color: #c9d1d9; }
  .guide-actions { display: flex; gap: 8px; }
  .progress-bar {
    width: 100%;
    height: 4px;
    background: #21262d;
    border-radius: 2px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    background: #58a6ff;
    transition: width 0.3s;
  }
  .pulse-ring-container {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 80px;
  }
  .pulse-ring {
    width: 60px;
    height: 60px;
    border-radius: 50%;
    border: 3px solid #58a6ff;
    display: flex;
    justify-content: center;
    align-items: center;
    opacity: 0.3;
    transition: all 0.3s;
  }
  .pulse-ring.active {
    opacity: 1;
    animation: pulse 1.5s ease-out infinite;
  }
  .pulse-inner {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: #58a6ff;
  }
  @keyframes pulse {
    0% { transform: scale(1); opacity: 1; box-shadow: 0 0 0 0 rgba(88,166,255,0.7); }
    50% { transform: scale(1.1); opacity: 0.8; box-shadow: 0 0 0 20px rgba(88,166,255,0); }
    100% { transform: scale(1); opacity: 1; box-shadow: 0 0 0 0 rgba(88,166,255,0); }
  }
  .results { width: 100%; }
  .result-item { font-size: 13px; color: #8b949e; margin: 4px 0; }
</style>
