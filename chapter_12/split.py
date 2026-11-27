import hashlib
import re


def normalise(text: str) -> str:
    """Lower-case, mask order numbers and digits, collapse whitespace."""
    text = re.sub(r"KS-\d{6}", "<order>", text)
    text = re.sub(r"\d+", "<n>", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def bucket(key: str, eval_share: float) -> str:
    """Stable assignment: the same customer always lands in the same split."""
    h = int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "eval" if h < eval_share else "train"


def clean_and_split(tickets: list[dict], eval_share: float = 0.2) -> dict[str, list[dict]]:
    seen: set[str] = set()
    out: dict[str, list[dict]] = {"train": [], "eval": []}
    for t in tickets:
        text = (t.get("text") or "").strip()
        if not text or not t.get("customer_id"):
            continue  # count and report these in a real pipeline
        key = normalise(text)
        if key in seen:
            continue  # same question, different order number: keep one
        seen.add(key)
        out[bucket(t["customer_id"], eval_share)].append({**t, "text": text})
    return out
