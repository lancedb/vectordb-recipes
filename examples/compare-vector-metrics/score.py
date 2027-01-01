"""Paired bootstrap of the change in mean reciprocal rank at three."""

import random


def validate(batch):
    if not isinstance(batch, dict) or set(batch) != {"ranks"}:
        raise ValueError("Supply only a ranks array.")
    pairs = batch["ranks"]
    if not isinstance(pairs, list) or not pairs:
        raise ValueError("Expected at least one pair.")
    if any(
        not isinstance(pair, list)
        or len(pair) != 2
        or any(type(rank) is not int or rank not in range(4) for rank in pair)
        for pair in pairs
    ):
        raise ValueError("Supply [l2, cosine] ranks from 0 to 3 for each query.")

    return pairs


def calculate(batch):
    pairs = validate(batch)
    # Six units per point keeps every reciprocal exact until the final division.
    points = (0, 6, 3, 2)
    changes = [points[right] - points[left] for left, right in pairs]
    size = len(changes)
    scale = 6 * size
    rng = random.Random(42)
    draws = sorted(sum(rng.choices(changes, k=size)) for _ in range(10_000))

    def score(value):
        return round(value / scale, 4)

    return {
        "queries": size,
        "l2_mrr": score(sum(points[left] for left, _ in pairs)),
        "cosine_mrr": score(sum(points[right] for _, right in pairs)),
        "change": score(sum(changes)),
        # Nearest-rank percentiles of 10,000 sorted draws, indexed from zero.
        "interval_95": [score(draws[249]), score(draws[9749])],
        "improved": sum(change > 0 for change in changes),
        "regressed": sum(change < 0 for change in changes),
    }
