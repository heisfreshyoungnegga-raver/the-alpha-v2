import asyncio
import functools
import threading
import time
from collections import defaultdict
from dataclasses import dataclass
from typing import Any


@dataclass
class MetricRecord:
    count: int = 0
    total_time: float = 0.0
    min_time: float = float("inf")
    max_time: float = 0.0
    errors: int = 0


class MetricsCollector:
    def __init__(self) -> None:
        self._metrics: dict[str, MetricRecord] = defaultdict(MetricRecord)
        self._lock = threading.Lock()

    def record(self, name: str, duration: float, error: bool = False) -> None:
        with self._lock:
            m = self._metrics[name]
            m.count += 1
            m.total_time += duration
            m.min_time = min(m.min_time, duration)
            m.max_time = max(m.max_time, duration)
            if error:
                m.errors += 1

    def get_stats(self, name: str) -> dict[str, Any] | None:
        with self._lock:
            m = self._metrics.get(name)
            if not m:
                return None
            return {
                "name": name,
                "count": m.count,
                "avg_ms": round((m.total_time / m.count) * 1000, 2) if m.count else 0,
                "min_ms": round(m.min_time * 1000, 2),
                "max_ms": round(m.max_time * 1000, 2),
                "total_ms": round(m.total_time * 1000, 2),
                "errors": m.errors,
                "error_rate": round(m.errors / m.count, 4) if m.count else 0,
            }

    def all_stats(self) -> dict[str, dict[str, Any]]:
        return {
            name: stats
            for name in list(self._metrics.keys())
            if (stats := self.get_stats(name)) is not None
        }

    def reset(self) -> None:
        with self._lock:
            self._metrics.clear()


_metrics = MetricsCollector()


def get_metrics() -> MetricsCollector:
    return _metrics


def timed(name: str | None = None):  # type: ignore[no-untyped-def]
    def decorator(func):  # type: ignore[no-untyped-def]
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
            metric_name = name or func.__name__
            start = time.perf_counter()
            try:
                result = await func(*args, **kwargs)
                _metrics.record(metric_name, time.perf_counter() - start)
                return result
            except Exception:
                _metrics.record(metric_name, time.perf_counter() - start, error=True)
                raise

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
            metric_name = name or func.__name__
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                _metrics.record(metric_name, time.perf_counter() - start)
                return result
            except Exception:
                _metrics.record(metric_name, time.perf_counter() - start, error=True)
                raise

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator
