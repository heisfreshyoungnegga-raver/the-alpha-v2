<script lang="ts">
  let { navigate, current }: { navigate: (page: string) => void; current: string } = $props()

  const pages = [
    { id: 'dashboard', label: 'Dashboard', icon: '◉' },
    { id: 'relay', label: 'Relay Monitor', icon: '◎' },
    { id: 'commands', label: 'Commands', icon: '⌘' },
    { id: 'guide', label: 'Guide', icon: '◎' },
    { id: 'providers', label: 'Providers', icon: '⚙' },
    { id: 'memory', label: 'Memory', icon: '◈' },
    { id: 'security', label: 'Security', icon: '🔒' },
    { id: 'users', label: 'Users', icon: '👤' },
    { id: 'settings', label: 'Settings', icon: '⚙' },
    { id: 'kids', label: 'Kids Mode', icon: '★' },
  ]
</script>

<aside class="sidebar">
  <div class="sidebar-header">
    <h1 class="logo">α</h1>
    <span class="logo-text">ALPHA</span>
  </div>
  <nav class="sidebar-nav">
    {#each pages as page}
      <button
        class="nav-item"
        class:active={current === page.id}
        onclick={() => navigate(page.id)}
      >
        <span class="nav-icon">{page.icon}</span>
        <span class="nav-label">{page.label}</span>
      </button>
    {/each}
  </nav>
</aside>

<style>
  .sidebar {
    width: 220px;
    background: #161b22;
    border-right: 1px solid #30363d;
    display: flex;
    flex-direction: column;
    padding: 16px 0;
    flex-shrink: 0;
  }

  .sidebar-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 0 20px 20px;
    border-bottom: 1px solid #30363d;
    margin-bottom: 12px;
  }

  .logo {
    font-size: 28px;
    color: #58a6ff;
    margin: 0;
  }

  .logo-text {
    font-size: 18px;
    font-weight: 600;
    color: #c9d1d9;
    letter-spacing: 2px;
  }

  .sidebar-nav {
    display: flex;
    flex-direction: column;
    gap: 2px;
    padding: 0 8px;
  }

  .nav-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 12px;
    border: none;
    border-radius: 6px;
    background: transparent;
    color: #8b949e;
    cursor: pointer;
    font-size: 14px;
    text-align: left;
    transition: all 0.15s;
  }

  .nav-item:hover {
    background: #1c2128;
    color: #c9d1d9;
  }

  .nav-item.active {
    background: #1f6feb22;
    color: #58a6ff;
  }

  .nav-icon { font-size: 16px; width: 20px; text-align: center; }
  .nav-label { font-size: 13px; }
</style>
