import asyncio

import pytest

from concurrent_calls import RetryableError, call_with_retry, run_all
from fusion import reciprocal_rank_fusion
from parse import parse_reply
from split import clean_and_split


async def _no_sleep(_):
    return None


def test_split_dedupes_and_keeps_customers_together():
    tickets = [
        {"customer_id": "c1", "text": "Where is KS-123456?"},
        {"customer_id": "c2", "text": "where is  KS-654321?"},
        {"customer_id": "c1", "text": "Refund please"},
        {"customer_id": None, "text": "no id"},
        {"customer_id": "c3", "text": "   "},
    ]
    out = clean_and_split(tickets, eval_share=0.5)
    texts = [t["text"] for s in out.values() for t in s]
    assert len(texts) == 2
    for split in out.values():
        for t in split:
            other = "eval" if split is out["train"] else "train"
            assert t["customer_id"] not in {x["customer_id"] for x in out[other]}


def test_retry_then_success(monkeypatch):
    monkeypatch.setattr("asyncio.sleep", _no_sleep)  # no real waiting in tests
    calls = {"n": 0}

    async def flaky(prompt):
        calls["n"] += 1
        if calls["n"] < 3:
            raise RetryableError
        return prompt.upper()

    assert asyncio.run(call_with_retry(flaky, "hi")) == "HI"
    assert calls["n"] == 3


def test_run_all_limits_concurrency_and_keeps_order():
    in_flight = {"now": 0, "max": 0}

    async def slow(prompt):
        in_flight["now"] += 1
        in_flight["max"] = max(in_flight["max"], in_flight["now"])
        await asyncio.sleep(0.01)
        in_flight["now"] -= 1
        if prompt == "bad":
            raise ValueError("not retryable")
        return prompt

    prompts = [f"p{i}" for i in range(20)] + ["bad"]
    out = asyncio.run(run_all(slow, prompts, limit=4))
    assert in_flight["max"] <= 4
    assert out[:20] == prompts[:20]
    assert isinstance(out[20], ValueError)


def test_parse_reply_handles_fences_and_rejects_unknown_sources():
    text = 'Sure!\n```json\n{"answer": "Unplug it.", "sources": ["m1#3"]}\n```'
    assert parse_reply(text, {"m1#3"}).answer == "Unplug it."
    with pytest.raises(ValueError, match="not given"):
        parse_reply(text, {"m2#1"})
    with pytest.raises(ValueError, match="unusable"):
        parse_reply("I think the answer is yes", {"m1#3"})


def test_rrf_rewards_agreement():
    keyword = ["a", "b", "c"]
    vector = ["b", "d", "a"]
    assert reciprocal_rank_fusion([keyword, vector], top=3) == ["b", "a", "d"]
