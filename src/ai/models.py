from dataclasses import dataclass


@dataclass
class ModelCapability:
    name: str
    provider: str
    context_window: int
    supports_vision: bool
    supports_tools: bool
    supports_streaming: bool
    max_tokens: int
    cost_per_million_input: float = 0.0
    cost_per_million_output: float = 0.0
    latency_p50_ms: float = 1000.0


MODEL_REGISTRY: dict[str, ModelCapability] = {
    "llama3.2:3b": ModelCapability(
        name="llama3.2:3b",
        provider="ollama",
        context_window=8192,
        supports_vision=False,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=2048,
    ),
    "llama3.2:1b": ModelCapability(
        name="llama3.2:1b",
        provider="ollama",
        context_window=8192,
        supports_vision=False,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=2048,
    ),
    "llama3.1:8b": ModelCapability(
        name="llama3.1:8b",
        provider="ollama",
        context_window=131072,
        supports_vision=False,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=4096,
    ),
    "qwen2.5:7b": ModelCapability(
        name="qwen2.5:7b",
        provider="ollama",
        context_window=32768,
        supports_vision=False,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=4096,
    ),
    "qwen2.5-vl:7b": ModelCapability(
        name="qwen2.5-vl:7b",
        provider="ollama",
        context_window=32768,
        supports_vision=True,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=4096,
    ),
    "phi3:14b": ModelCapability(
        name="phi3:14b",
        provider="ollama",
        context_window=4096,
        supports_vision=False,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=2048,
    ),
    "deepseek-r1:7b": ModelCapability(
        name="deepseek-r1:7b",
        provider="ollama",
        context_window=16384,
        supports_vision=False,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=4096,
    ),
    "gpt-4o-mini": ModelCapability(
        name="gpt-4o-mini",
        provider="openai",
        context_window=128000,
        supports_vision=True,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=16384,
        cost_per_million_input=0.15,
        cost_per_million_output=0.60,
    ),
    "gpt-4o": ModelCapability(
        name="gpt-4o",
        provider="openai",
        context_window=128000,
        supports_vision=True,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=16384,
        cost_per_million_input=2.50,
        cost_per_million_output=10.00,
    ),
    "claude-3-haiku-20240307": ModelCapability(
        name="claude-3-haiku-20240307",
        provider="anthropic",
        context_window=200000,
        supports_vision=True,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=4096,
        cost_per_million_input=0.25,
        cost_per_million_output=1.25,
    ),
    "claude-sonnet-4-20250514": ModelCapability(
        name="claude-sonnet-4-20250514",
        provider="anthropic",
        context_window=200000,
        supports_vision=True,
        supports_tools=True,
        supports_streaming=True,
        max_tokens=8192,
        cost_per_million_input=3.00,
        cost_per_million_output=15.00,
    ),
}


def get_model_capability(model_name: str) -> ModelCapability | None:
    return MODEL_REGISTRY.get(model_name)


def list_available_providers() -> list[str]:
    return list({m.provider for m in MODEL_REGISTRY.values()})


def list_models_by_provider(provider: str) -> list[ModelCapability]:
    return [m for m in MODEL_REGISTRY.values() if m.provider == provider]


def list_vision_models() -> list[ModelCapability]:
    return [m for m in MODEL_REGISTRY.values() if m.supports_vision]


def list_tool_models() -> list[ModelCapability]:
    return [m for m in MODEL_REGISTRY.values() if m.supports_tools]
