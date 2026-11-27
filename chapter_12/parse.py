import json
import re

from pydantic import BaseModel, ValidationError


class Reply(BaseModel):
    answer: str
    sources: list[str]
    declined: bool = False


def first_json_object(text: str) -> dict:
    """Find the first JSON object in model output, ignoring code fences and chatter."""
    text = re.sub(r"```(?:json)?", "", text)
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = decoder.raw_decode(text, i)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                return obj
    raise ValueError("no JSON object found")


def parse_reply(text: str, allowed_sources: set[str]) -> Reply:
    try:
        reply = Reply.model_validate(first_json_object(text))
    except (ValueError, ValidationError) as err:
        raise ValueError(f"unusable reply: {err}") from err
    unknown = set(reply.sources) - allowed_sources
    if unknown:
        raise ValueError(f"cites sources it was not given: {sorted(unknown)}")
    return reply
