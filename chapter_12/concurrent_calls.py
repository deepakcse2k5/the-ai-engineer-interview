import asyncio
import random


class RetryableError(Exception):
    """Rate limits, timeouts and 5xx responses: worth retrying."""


async def call_with_retry(call, prompt: str, attempts: int = 4, timeout: float = 30.0) -> str:
    for attempt in range(attempts):
        try:
            return await asyncio.wait_for(call(prompt), timeout)
        except (RetryableError, TimeoutError):
            if attempt == attempts - 1:
                raise
            await asyncio.sleep(min(8.0, 0.5 * 2**attempt) * random.uniform(0.5, 1.5))
    raise AssertionError("unreachable")


async def run_all(call, prompts: list[str], limit: int = 8) -> list[str | Exception]:
    """At most `limit` calls at once; results in input order; failures returned, not raised."""
    sem = asyncio.Semaphore(limit)

    async def one(p: str) -> str:
        async with sem:
            return await call_with_retry(call, p)

    return await asyncio.gather(*(one(p) for p in prompts), return_exceptions=True)
