import asyncio
from typing import Any


class InnerMonologue:
    def __init__(self) -> None:
        self._prefetched_context: dict[str, Any] | None = None
        self._ready_event = asyncio.Event()

    async def prefetch_context(self, llm_router: Any, context_builder: Any) -> bool:
        try:
            recent = context_builder.get_recent(3)
            context = "\n".join(m.get("content", "") for m in recent)
            if not context:
                return False
            result = await llm_router.generate(
                prompt=f"Summarize recent context in one sentence: {context[:500]}",
                max_tokens=100,
            )
            self._prefetched_context = result
            self._ready_event.set()
            return True
        except Exception:
            self._ready_event.set()
            return False

    async def wait_for_prefetch(self, timeout: float = 2.0) -> dict[str, Any] | None:
        try:
            await asyncio.wait_for(self._ready_event.wait(), timeout=timeout)
        except TimeoutError:
            return None
        return self._prefetched_context

    def reset(self) -> None:
        self._prefetched_context = None
        self._ready_event.clear()
