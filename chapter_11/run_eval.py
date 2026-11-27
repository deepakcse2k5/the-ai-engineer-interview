"""Score the take-home QA service on a small labelled set and print rates with intervals."""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def load_jsonl(path: str) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def wilson(passed: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval for a pass rate; behaves well for small n."""
    p = passed / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return centre - half, centre + half


def grade(item: dict, reply: dict) -> bool:
    """Answerable: right manual cited and judged correct. Unanswerable: declined."""
    if not item["answerable"]:
        return reply["declined"]
    return not reply["declined"] and item["source"] in reply["sources"] and reply["correct"]


def report(items: list[dict], replies: dict[str, dict]) -> None:
    groups = defaultdict(list)
    for item in items:
        slice_name = "answerable" if item["answerable"] else "unanswerable"
        groups[slice_name].append(grade(item, replies[item["id"]]))
    for name, results in sorted(groups.items()):
        n, k = len(results), sum(results)
        lo, hi = wilson(k, n)
        print(f"{name:<13} {k:>3}/{n:<3} {k / n:5.0%}  (95% CI {lo:.0%} to {hi:.0%})")


if __name__ == "__main__":
    items = load_jsonl(sys.argv[1])  # questions with labels
    replies = {r["id"]: r for r in load_jsonl(sys.argv[2])}  # service output, judge verdicts
    report(items, replies)
