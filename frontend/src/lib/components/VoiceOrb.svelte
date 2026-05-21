<script lang="ts">
  import { getVoiceState } from '../stores/voice'

  const voice = getVoiceState()

  $effect(() => {
    const s = voice.state
  })

  const colors: Record<string, string> = {
    idle: '#4A90D9',
    listening: '#00E676',
    processing: '#FF9800',
    speaking: '#E040FB',
    error: '#FF1744',
  }

  const messages: Record<string, string> = {
    idle: 'Say "Hey Alpha"',
    listening: 'Listening...',
    processing: 'Thinking...',
    speaking: 'Speaking...',
    error: 'Error',
  }
</script>

<div class="orb-container">
  <div
    class="orb"
    style="background: radial-gradient(circle at 30% 30%, {colors[voice.state] || colors.idle}, transparent)"
  >
    <div class="orb-ring" style="border-color: {colors[voice.state] || colors.idle}"></div>
    <div class="orb-core" style="background: {colors[voice.state] || colors.idle}"></div>
  </div>
  <span class="orb-label">{messages[voice.state] || messages.idle}</span>
  {#if voice.confidence > 0}
    <span class="orb-confidence">{Math.round(voice.confidence * 100)}%</span>
  {/if}
  {#if voice.transcript}
    <p class="orb-transcript">{voice.transcript}</p>
  {/if}
</div>

<style>
  .orb-container {
    position: fixed;
    bottom: 32px;
    right: 32px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    z-index: 1000;
  }

  .orb {
    width: 80px;
    height: 80px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    position: relative;
    animation: pulse 2s ease-in-out infinite;
  }

  .orb-ring {
    position: absolute;
    width: 100%;
    height: 100%;
    border-radius: 50%;
    border: 2px solid;
    opacity: 0.4;
    animation: ring-pulse 2s ease-in-out infinite;
  }

  .orb-core {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    opacity: 0.8;
  }

  .orb-label {
    color: #8b949e;
    font-size: 12px;
    white-space: nowrap;
  }

  .orb-confidence {
    color: #58a6ff;
    font-size: 11px;
  }

  .orb-transcript {
    color: #c9d1d9;
    font-size: 13px;
    max-width: 200px;
    text-align: center;
    margin: 0;
  }

  @keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.05); }
  }

  @keyframes ring-pulse {
    0%, 100% { transform: scale(1); opacity: 0.4; }
    50% { transform: scale(1.2); opacity: 0.1; }
  }
</style>
