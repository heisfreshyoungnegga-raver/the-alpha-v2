from pathlib import Path

import yaml
from pydantic import BaseModel


class LLMProviderConfig(BaseModel):
    base_url: str = ""
    api_key: str = ""
    api_type: str = "ollama"


class LLMConfig(BaseModel):
    default_provider: str = "ollama"
    default_model: str = "llama3.2:3b"
    fallback_model: str = "llama3.2:1b"
    temperature: float = 0.7
    max_tokens: int = 2048
    timeout_seconds: int = 30
    providers: dict[str, LLMProviderConfig] = {}


class VoiceConfig(BaseModel):
    enabled: bool = True
    wake_word: str = "hey_alpha"
    wake_confidence: float = 0.7
    vad_threshold: float = 0.5
    vad_min_speech_duration_ms: int = 300
    vad_min_silence_duration_ms: int = 500
    stt_model: str = "moonshine/tiny"
    tts_model: str = "kokoro-82m"
    noise_reduction: bool = True
    noise_model: str = "deepfilternet3"
    sample_rate: int = 16000
    channels: int = 1
    chunk_duration_ms: int = 100
    input_device: int | None = None
    output_device: int | None = None
    listen_timeout_seconds: int = 10
    pre_fetch_context: bool = True
    inner_monologue: bool = True


class BrowserConfig(BaseModel):
    headless: bool = False
    default_timeout_ms: int = 10000
    stealth_mode: bool = True


class AutomationConfig(BaseModel):
    enabled: bool = True
    default_delay_ms: int = 500
    safety_confirm_tier: str = "REVIEW"
    max_retries: int = 3
    browser: BrowserConfig = BrowserConfig()


class TierConfig(BaseModel):
    max_automation_steps: int = 5
    requires_confirm: bool = False


class VaultConfig(BaseModel):
    algorithm: str = "AES-256-GCM"
    key_iterations: int = 600000
    auto_lock_minutes: int = 15


class IdentityConfig(BaseModel):
    voice_auth_threshold: float = 0.75
    default_tier: str = "STANDARD"
    tiers: dict[str, TierConfig] = {
        "STANDARD": TierConfig(max_automation_steps=5, requires_confirm=False),
        "REVIEW": TierConfig(max_automation_steps=20, requires_confirm=True),
        "TRUSTED": TierConfig(max_automation_steps=100, requires_confirm=False),
        "ADMIN": TierConfig(max_automation_steps=-1, requires_confirm=False),
    }


class LockdownConfig(BaseModel):
    max_failures: int = 3
    lockout_duration_minutes: int = 30
    password_recovery: bool = True


class RateLimitConfig(BaseModel):
    max_commands_per_minute: int = 30
    max_commands_per_hour: int = 200


class AntiSpoofingConfig(BaseModel):
    enabled: bool = False
    model: str = "aasist"
    threshold: float = 0.5


class AudioForensicsConfig(BaseModel):
    enabled: bool = False
    watermark_detection: bool = True


class SecurityConfig(BaseModel):
    vault: VaultConfig = VaultConfig()
    identity: IdentityConfig = IdentityConfig()
    lockdown: LockdownConfig = LockdownConfig()
    rate_limit: RateLimitConfig = RateLimitConfig()
    anti_spoofing: AntiSpoofingConfig = AntiSpoofingConfig()
    audio_forensics: AudioForensicsConfig = AudioForensicsConfig()


class VisionConfig(BaseModel):
    enabled: bool = True
    capture_fps: int = 5
    omniparser_model: str = "omniparser-v2"
    uia_enabled: bool = True
    click_confidence: float = 0.8
    guide_overlay: bool = True
    guide_color: str = "#00FF00"
    bezier_duration_ms: int = 300
    voice_sync_delay_ms: int = 150


class MemoryConfig(BaseModel):
    enabled: bool = True
    mem0_enabled: bool = True
    graphiti_enabled: bool = True
    knowledge_store: str = "sqlite"
    watch_learn: bool = True
    max_recordings: int = 50
    poison_scan: bool = True
    gdpr_compliant: bool = True


class AdaptationConfig(BaseModel):
    enabled: bool = False
    refinement_interval_minutes: int = 60
    mental_model_graduation_steps: int = 5
    max_strategies_per_task: int = 10
    fts5_search: bool = True


class StorageConfig(BaseModel):
    max_db_size_mb: int = 500
    screenshot_retention_days: int = 7
    audio_retention_days: int = 3
    log_retention_days: int = 30
    cleanup_interval_hours: int = 6
    forensic_retention_days: int = 90


class MonitoringConfig(BaseModel):
    metrics_enabled: bool = True
    metrics_port: int = 9090
    health_check_interval_seconds: int = 30
    performance_logging: bool = True


class FrontendConfig(BaseModel):
    port: int = 5173
    theme: str = "dark"
    kids_mode: bool = False
    orb_idle_color: str = "#4A90D9"
    orb_listening_color: str = "#00E676"
    orb_processing_color: str = "#FF9800"
    orb_speaking_color: str = "#E040FB"
    orb_error_color: str = "#FF1744"


class RelayConfig(BaseModel):
    enabled: bool = True
    max_sessions: int = 100
    session_timeout_minutes: int = 30
    switch_cooldown_seconds: int = 10
    context_window: int = 20
    circuit_breaker_threshold: int = 5
    circuit_breaker_reset_seconds: int = 60


class APIConfig(BaseModel):
    ws_port: int = 8765
    http_port: int = 8732
    auth_token: str = ""
    cors_origins: list[str] = ["http://localhost:5173"]


class AlphaConfig(BaseModel):
    version: str = "2.0.0"
    data_dir: str = "~/.alpha"
    log_level: str = "INFO"
    debug: bool = False
    relay: RelayConfig = RelayConfig()
    llm: LLMConfig = LLMConfig()
    voice: VoiceConfig = VoiceConfig()
    automation: AutomationConfig = AutomationConfig()
    security: SecurityConfig = SecurityConfig()
    vision: VisionConfig = VisionConfig()
    memory: MemoryConfig = MemoryConfig()
    adaptation: AdaptationConfig = AdaptationConfig()
    storage: StorageConfig = StorageConfig()
    monitoring: MonitoringConfig = MonitoringConfig()
    frontend: FrontendConfig = FrontendConfig()
    api: APIConfig = APIConfig()

    @classmethod
    def load(cls, path: str = "config.yaml") -> "AlphaConfig":
        p = Path(path).expanduser().resolve()
        if not p.exists():
            return cls()
        with open(p) as f:
            data = yaml.safe_load(f)
        if not data or "alpha" not in data:
            return cls()
        return cls(**data.get("alpha", {}))

    def save(self, path: str = "config.yaml") -> None:
        p = Path(path).expanduser().resolve()
        with open(p, "w") as f:
            yaml.dump({"alpha": self.model_dump()}, f, default_flow_style=False)

    @property
    def data_path(self) -> Path:
        return Path(self.data_dir).expanduser().resolve()

    @property
    def db_path(self) -> Path:
        return self.data_path / "alpha.db"

    @property
    def log_dir(self) -> Path:
        return self.data_path / "logs"

    @property
    def capture_dir(self) -> Path:
        return self.data_path / "captures"

    @property
    def audio_dir(self) -> Path:
        return self.data_path / "audio"

    @property
    def forensic_dir(self) -> Path:
        return self.data_path / "forensics"
