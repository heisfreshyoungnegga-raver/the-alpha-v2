# THE ALPHA v2.0 — Agent Brief

## Project Overview
Voice-controlled AI automation desktop assistant. Desktop native (Tauri v2), Python asyncio backend, Svelte 5 frontend.

## Repository Structure
```
THE ALPHA v.2/
├── src/                     # Python backend (62 files, 17 packages)
│   ├── core/               # Config, database, event bus, startup, logger
│   ├── security/           # Vault, identity, lockdown, audit, LTL, forensics
│   ├── ai/                 # LLM router, models, intent, context, inner monologue
│   ├── voice/              # VAD, capture, noise, STT, TTS, pipeline, listener
│   ├── automation/         # Desktop, browser, keyboard, handlers, safety, executor
│   ├── vision/             # Capture, OmniParser, UIA, click, grounding, guide/
│   ├── relay/              # Relay agent, context, interceptor, switch, bundle, state
│   ├── memory/             # Store, Mem0, Graphiti, poison scanner, GDPR, watch/
│   ├── adaptation/         # Gate, failure adapter, mental model, strategy store
│   ├── api/                # HTTP (FastAPI), WebSocket, auth
│   └── utils/              # File utils, metrics, retry, system, version
├── frontend/               # Svelte 5 SPA (10 pages, 4 components)
│   └── src/
│       ├── pages/          # Dashboard, Login, Settings, etc. (10 pages)
│       └── lib/            # VoiceOrb, Sidebar, TopBar, PageShell, api.ts
├── src-tauri/              # Rust Tauri v2 shell
├── tests/                  # 9 test suites, 64 tests
├── .github/workflows/      # CI/CD pipeline
├── DEVLOG.md               # Development history
├── AGENT_BRIEF.md          # This file — agent handoff instructions
├── NOTICE                  # Proprietary license notice
└── .gitignore              # Standard ignores
```

## Running the App
```bash
python -m src                        # Start Python backend (boots in <1s)
cd frontend && npm run dev           # Start Svelte dev server
npm run tauri build                  # Build native desktop binary
```

## Key Configuration
- **Database**: `~/.alpha/alpha.db` (auto-created, SQLite WAL mode)
- **Config**: `config.yaml` (auto-generated defaults)
- **LLM**: Ollama default, configurable via LiteLLM in config.yaml
- **Voice**: Kokoro-82M TTS, Moonshine Tiny STT, OpenWakeWord, DeepFilterNet 3

## Testing & Code Quality
```bash
python -m pytest tests/ -q --no-cov          # 64 tests, all passing
python -m mypy src/                           # --strict, 0 errors
python -m ruff check src/                     # Clean
python -m ruff format src/ --check            # Formatted
python -m bandit -r src/ -c pyproject.toml    # Security scan
```

## Dependencies (external models needed for runtime)
- Ollama (LLM)
- Kokoro-82M (TTS)
- OpenWakeWord (wake word detection)
- DeepFilterNet 3 (noise reduction)
- Moonshine Tiny (STT)
- OmniParser v2 (vision/UI grounding)
- Playwright (browser automation)

## Known Limitations
1. **Poison scanner**: RUF001 warnings in `poison_scanner.py` are intentional — uses actual Cyrillic/Unicode chars for homoglyph detection
2. **Import guard**: `import_guard.py` makes some code paths unreachable to static analysis (`type: ignore[unreachable]`)
3. **Tauri build**: Requires Rust toolchain (not present on build machine)
4. **pyaudio**: Requires MSVC build tools on Windows; skip with `pip install -e . --no-deps && pip install <other deps>`
5. **Windows only**: Some automation features (UIA, pywinauto) are Windows-specific
6. **No mock data**: All modules return sensible defaults when external models unavailable

## Agent Handoff Notes
- The app boots successfully and enters its main event loop
- WebSocket on port 8765 for real-time UI
- HTTP API on port 8766 (FastAPI)
- All 64 tests pass, mypy --strict clean, ruff clean
- CI/CD pipeline in `.github/workflows/ci.yml` handles lint, type-check, test, security
- First-time setup: `pip install -e ".[dev]"`, `cd frontend && npm install`
- To skip problematic pyaudio on Windows: `pip install the-alpha[dev]` (excludes pyaudio from main)
