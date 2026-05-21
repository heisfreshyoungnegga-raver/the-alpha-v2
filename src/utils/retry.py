import asyncio
import functools
import logging
from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


async def async_retry(
    func: Callable[..., Any],
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    backoff: float = 2.0,
    exceptions: tuple[Any, ...] = (Exception,),
) -> Callable[..., Any]:
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
        last_exception = None
        delay = base_delay
        for attempt in range(max_retries + 1):
            try:
                return await func(*args, **kwargs)
            except exceptions as e:
                last_exception = e
                if attempt == max_retries:
                    raise
                logging.warning(f"Retry {attempt + 1}/{max_retries} for {func.__name__}: {e}")
                await asyncio.sleep(min(delay, max_delay))
                delay *= backoff
        raise last_exception  # type: ignore

    return wrapper


def sync_retry(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
    backoff: float = 2.0,
    exceptions: tuple[Any, ...] = (Exception,),
) -> Callable[..., Any]:
    def decorator(func):  # type: ignore[no-untyped-def]
        @functools.wraps(func)
        def wrapper(*args, **kwargs):  # type: ignore[no-untyped-def]
            import time

            last_exception = None
            delay = base_delay
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == max_retries:
                        raise
                    logging.warning(f"Retry {attempt + 1}/{max_retries} for {func.__name__}: {e}")
                    time.sleep(min(delay, max_delay))
                    delay *= backoff
            raise last_exception  # type: ignore

        return wrapper

    return decorator
