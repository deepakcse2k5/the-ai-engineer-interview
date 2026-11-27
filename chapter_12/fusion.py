from collections import defaultdict


def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60, top: int = 10) -> list[str]:
    """Merge ranked lists of ids: each list adds 1 / (k + rank) for every id it contains."""
    scores: dict[str, float] = defaultdict(float)
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            scores[doc_id] += 1 / (k + rank)
    return sorted(scores, key=lambda d: (-scores[d], d))[:top]
