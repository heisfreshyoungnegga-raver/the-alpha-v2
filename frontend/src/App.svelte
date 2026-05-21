<script lang="ts">
  import Sidebar from './lib/components/Sidebar.svelte'
  import TopBar from './lib/components/TopBar.svelte'
  import VoiceOrb from './lib/components/VoiceOrb.svelte'
  import Dashboard from './pages/Dashboard.svelte'
  import Login from './pages/Login.svelte'
  import Settings from './pages/Settings.svelte'
  import RelayMonitor from './pages/RelayMonitor.svelte'
  import CommandHistory from './pages/CommandHistory.svelte'
  import Guide from './pages/Guide.svelte'
  import Providers from './pages/Providers.svelte'
  import MemoryExplorer from './pages/MemoryExplorer.svelte'
  import SecurityConsole from './pages/SecurityConsole.svelte'
  import UserManagement from './pages/UserManagement.svelte'
  import KidsMode from './pages/KidsMode.svelte'

  let currentPage = $state('dashboard')
  let isLoggedIn = $state(false)

  function navigate(page: string) {
    currentPage = page
  }
</script>

<div class="app-shell">
  {#if !isLoggedIn}
    <Login on:login={() => isLoggedIn = true} />
  {:else}
    <Sidebar {navigate} current={currentPage} />
    <div class="main-area">
      <TopBar />
      <div class="page-content">
        {#if currentPage === 'dashboard'}
          <Dashboard />
        {:else if currentPage === 'settings'}
          <Settings />
        {:else if currentPage === 'relay'}
          <RelayMonitor />
        {:else if currentPage === 'commands'}
          <CommandHistory />
        {:else if currentPage === 'guide'}
          <Guide />
        {:else if currentPage === 'providers'}
          <Providers />
        {:else if currentPage === 'memory'}
          <MemoryExplorer />
        {:else if currentPage === 'security'}
          <SecurityConsole />
        {:else if currentPage === 'users'}
          <UserManagement />
        {:else if currentPage === 'kids'}
          <KidsMode />
        {:else}
          <div class="placeholder-page">
            <h2>{currentPage}</h2>
            <p>Coming soon</p>
          </div>
        {/if}
      </div>
      <VoiceOrb />
    </div>
  {/if}
</div>

<style>
  .app-shell {
    display: flex;
    width: 100vw;
    height: 100vh;
    background: #0d1117;
  }

  .main-area {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .page-content {
    flex: 1;
    padding: 24px;
    overflow-y: auto;
  }

  .placeholder-page {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    height: 100%;
    color: #484f58;
  }

  .placeholder-page h2 {
    text-transform: capitalize;
    margin-bottom: 8px;
  }
</style>
