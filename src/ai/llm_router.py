import time
from typing import Any

from src.ai.models import MODEL_REGISTRY, get_model_capability


class HealthScore:
    def __init__(self) -> None:
        self.success_count = 0
        self.failure_count = 0
        self.total_latency_ms = 0.0
        self.last_error: str | None = None
        self.last_used: float = 0.0

    @property
    def avg_latency_ms(self) -> float:
        total = self.success_count + self.failure_count
        if total == 0:
            return 0.0
        return self.total_latency_ms / total

    @property
    def success_rate(self) -> float:
        total = self.success_count + self.failure_count
        if total == 0:
            return 1.0
        return self.success_count / total

    def record_success(self, latency_ms: float) -> None:
        self.success_count += 1
        self.total_latency_ms += latency_ms
        self.last_used = time.time()

    def record_failure(self, error: str) -> None:
        self.failure_count += 1
        self.last_error = error
        self.last_used = time.time()


class LLMRouter:
    def __init__(self, config: Any) -> None:
        self._config = config
        self._health: dict[str, HealthScore] = {}
        self._current_model: str = config.default_model
        self._current_provider: str = config.default_provider
        self._running = False

    async def initialize(self) -> None:
        self._running = True
        for model_name in MODEL_REGISTRY:
            self._health[model_name] = HealthScore()
        self._current_model = self._config.default_model
        self._current_provider = self._config.default_provider

    async def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        stream: bool = False,
    ) -> dict[str, Any]:
        model_name = model or self._current_model
        temp = temperature if temperature is not None else self._config.temperature
        tokens = max_tokens or self._config.max_tokens
        start = time.perf_counter()

        try:
            import litellm

            provider_config = self._config.providers.get(self._current_provider)
            if not provider_config:
                return self._fallback_response(prompt, system_prompt)

            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            api_base = provider_config.base_url if provider_config.base_url else None

            response = await litellm.acompletion(
                model=f"{self._current_provider}/{model_name}",
                messages=messages,
                temperature=temp,
                max_tokens=tokens,
                api_base=api_base,
                api_key=provider_config.api_key or None,
                stream=stream,
            )

            latency = time.perf_counter() - start
            self._health[model_name].record_success(latency * 1000)

            if stream:
                return {"model": model_name, "stream": response}

            content = response.choices[0].message.content if response.choices else ""
            return {
                "model": model_name,
                "provider": self._current_provider,
                "content": content,
                "tokens": {
                    "prompt": response.usage.prompt_tokens
                    if hasattr(response, "usage") and response.usage
                    else 0,
                    "completion": response.usage.completion_tokens
                    if hasattr(response, "usage") and response.usage
                    else 0,
                    "total": response.usage.total_tokens
                    if hasattr(response, "usage") and response.usage
                    else 0,
                },
                "latency_ms": round(latency * 1000, 2),
            }

        except Exception as e:
            latency = time.perf_counter() - start
            self._health[model_name].record_failure(str(e))
            return self._fallback_response(prompt, system_prompt, error=str(e))

    def _fallback_response(
        self, _prompt: str, _system_prompt: str = "", error: str = ""
    ) -> dict[str, Any]:
        return {
            "model": self._current_model,
            "provider": self._current_provider,
            "content": "",
            "tokens": {"prompt": 0, "completion": 0, "total": 0},
            "latency_ms": 0,
            "error": error or "Model unavailable",
        }

    async def switch_model(self, model_name: str, provider: str | None = None) -> bool:
        capability = get_model_capability(model_name)
        if not capability:
            return False
        self._current_model = model_name
        if provider:
            self._current_provider = provider
        else:
            self._current_provider = capability.provider
        if model_name not in self._health:
            self._health[model_name] = HealthScore()
        return True

    @property
    def current_model(self) -> str:
        return self._current_model

    @property
    def current_provider(self) -> str:
        return self._current_provider

    def get_health(self, model_name: str | None = None) -> dict[str, Any]:
        if model_name:
            h = self._health.get(model_name)
            if h:
                return {
                    "model": model_name,
                    "success_rate": h.success_rate,
                    "avg_latency_ms": round(h.avg_latency_ms, 2),
                    "total_calls": h.success_count + h.failure_count,
                    "last_error": h.last_error,
                }
            return {}
        return {
            name: {
                "model": name,
                "success_rate": h.success_rate,
                "avg_latency_ms": round(h.avg_latency_ms, 2),
                "total_calls": h.success_count + h.failure_count,
                "last_error": h.last_error,
            }
            for name, h in self._health.items()
            if h.success_count + h.failure_count > 0
        }

    def get_best_model(
        self, requires_vision: bool = False, requires_tools: bool = False
    ) -> str | None:
        candidates = []
        for name, h in self._health.items():
            cap = get_model_capability(name)
            if not cap:
                continue
            if requires_vision and not cap.supports_vision:
                continue
            if requires_tools and not cap.supports_tools:
                continue
            if h.success_count + h.failure_count > 0:
                candidates.append((name, h.success_rate))
        if not candidates:
            return self._current_model
        candidates.sort(key=lambda x: -x[1])
        return candidates[0][0]

    async def shutdown(self) -> None:
        self._running = False
