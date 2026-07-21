# THE ALPHA v2.0

Voice-controlled AI automation assistant with native desktop integration.

## Architecture

- **Python Core(PHP)** — Async event-driven backend (voice, AI, automation, memory, security)
- **Svelte Frontend** — Native UI inside Tauri webview
- **Tauri v2** — Native shell (system tray, global hotkeys, auto-start, sidecar process manager)

## Quick Start

```bash
# Install Python dependencies
pip install -e .

# Install frontend dependencies
cd frontend && npm install

# Run in development mode
python -m src

# Build Tauri desktop app
cd .. && npm run tauri build
```

## Requirements

- Python 3.11+
- Node.js 18+
- Rust toolchain (for Tauri build)
- Ollama (for local models)
- Microphone access

## Configuration

Edit `config.yaml` to configure models, voice settings, security, and automation.

## License

Proprietary. See NOTICE.
