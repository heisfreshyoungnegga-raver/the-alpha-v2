<script lang="ts">
  let username = $state('')
  let password = $state('')
  let error = $state('')
  let loading = $state(false)
</script>

<div class="login-screen">
  <div class="login-card">
    <h1 class="login-logo">α</h1>
    <h2 class="login-title">THE ALPHA</h2>
    <p class="login-subtitle">Voice-controlled AI Assistant</p>
    <form onsubmit={(e) => {
      e.preventDefault()
      if (!username) { error = 'Enter username'; return }
      loading = true
      error = ''
      setTimeout(() => {
        loading = false
      }, 500)
    }}>
      <div class="form-group">
        <input
          class="form-input"
          type="text"
          placeholder="Username"
          bind:value={username}
          disabled={loading}
        />
      </div>
      <div class="form-group">
        <input
          class="form-input"
          type="password"
          placeholder="Password"
          bind:value={password}
          disabled={loading}
        />
      </div>
      {#if error}
        <p class="form-error">{error}</p>
      {/if}
      <button class="login-btn" type="submit" disabled={loading}>
        {loading ? 'Connecting...' : 'Sign In'}
      </button>
    </form>
    <p class="login-hint">Or say "Hey Alpha" to login with voice</p>
  </div>
</div>

<style>
  .login-screen {
    width: 100vw;
    height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #0d1117;
  }

  .login-card {
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    padding: 40px;
    width: 360px;
    text-align: center;
  }

  .login-logo {
    font-size: 48px;
    color: #58a6ff;
    margin: 0 0 8px;
  }

  .login-title {
    font-size: 22px;
    font-weight: 600;
    color: #c9d1d9;
    margin: 0 0 4px;
    letter-spacing: 3px;
  }

  .login-subtitle {
    font-size: 13px;
    color: #8b949e;
    margin: 0 0 32px;
  }

  .form-group {
    margin-bottom: 16px;
  }

  .form-input {
    width: 100%;
    padding: 10px 14px;
    border: 1px solid #30363d;
    border-radius: 6px;
    background: #0d1117;
    color: #c9d1d9;
    font-size: 14px;
    outline: none;
    box-sizing: border-box;
  }

  .form-input:focus {
    border-color: #58a6ff;
  }

  .form-error {
    color: #da3633;
    font-size: 13px;
    margin: 0 0 12px;
  }

  .login-btn {
    width: 100%;
    padding: 10px;
    background: #238636;
    color: white;
    border: none;
    border-radius: 6px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
  }

  .login-btn:hover { background: #2ea043; }
  .login-btn:disabled { opacity: 0.6; cursor: not-allowed; }

  .login-hint {
    font-size: 12px;
    color: #484f58;
    margin: 24px 0 0;
  }
</style>
