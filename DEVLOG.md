# THE ALPHA v2.0 — Development Log

## Build Session (2026-05-21)

### Goal
Build THE ALPHA v2.0 from scratch — a voice-controlled AI automation desktop assistant — as a real MVP product with all 15 phases implemented, no demo code, no mock data.

### Architecture
- **Desktop native**: Tauri v2 Rust shell + Python asyncio core sidecar + Svelte 5 frontend
- **Database**: SQLite (WAL mode), zero-config, stored at `~/.alpha/alpha.db`
- **Auth/Security**: Argon2id + AES-256-GCM vault, identity tiers, lockdown, LTL invariant checker
- **Voice Pipeline**: VAD → capture → noise reduction → wake word → STT → TTS
- **Automation**: Desktop/browser/keyboard control with safety sandbox
- **Memory**: Knowledge store, Mem0 long-term, Graphiti knowledge graph, watch/record/replay, GDPR
- **Adaptation**: Mental model tracker, failure pattern learning, strategy store
- **Relay**: Session lifecycle, circuit breaker, vault-encrypted message intercept, switch detection
- **API**: FastAPI HTTP + WebSocket for real-time UI communication
- **Vision**: Screen capture, OmniParser v2, UI Automation tree, guide overlay/pointer

### Build Statistics
| Metric | Value |
|--------|-------|
| Python source files | 62 across 17 packages |
| Svelte 5 frontend files | 14 (10 pages + 4 components) |
| Rust Tauri files | 4 (main.rs, build.rs, Cargo.toml, conf) |
| Test files | 9 test suites |
| Total tests | 64 (all passing) |
| Build time | Complete in single session |

### Key Changes Made
1. Fixed `relay_agent.create_session()` to look up user primary key from username instead of passing string directly to INTEGER FK column
2. Improved `poison_scanner` gibberish detection: keyboard-row detection, no-vowel check, per-word minimum length
3. All `__init__` methods annotated with `-> None` return types for mypy compliance
4. Added generic type arguments throughout for mypy --strict

### Known Issues
- `poison_scanner.py` RUF001 warnings are intentional (homoglyph mappings use actual Unicode characters)
- Some import guard code paths are unreachable to static analysis (type: ignore[unreachable])
- Tauri build requires Rust toolchain (not present on build machine)
- pyaudio requires MSVC build tools on Windows (optional dep)

### Next Steps for Agent Handoff
See AGENT_BRIEF.md for detailed instructions.
