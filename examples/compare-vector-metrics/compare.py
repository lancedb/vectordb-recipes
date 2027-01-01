"""Compare L2 and cosine on the same labeled queries, without a vector index."""

import json
import tempfile

from score import calculate


def rank(table, vector, expected, metric):
    query = table.search(vector).distance_type(metric)
    hits = query.select(["id", "_distance"]).limit(3).to_list()
    for position, hit in enumerate(hits, 1):
        if hit["id"] == expected:
            return position
    return 0


def snapshot(table, judgments):
    """Keep the ranks together so a bootstrap draw always sees both outcomes."""
    return {
        "ranks": [
            [rank(table, vector, expected, metric) for metric in ("l2", "cosine")]
            for vector, expected in judgments
        ]
    }


def example():
    import lancedb

    documents = [
        {"id": "a", "vector": [4.0, 0.0]},
        {"id": "b", "vector": [1.0, 0.2]},
        {"id": "c", "vector": [0.0, 3.0]},
        {"id": "d", "vector": [0.25, 1.0]},
        {"id": "e", "vector": [1.25, 1.25]},
    ]
    judgments = [
        ([1.0, 0.0], "a"),
        ([0.0, 1.0], "c"),
        ([0.9, 0.01], "b"),
        ([0.25, 1.0], "d"),
        ([1.2, 1.25], "e"),
        ([4.0, 0.2], "a"),
    ]
    with tempfile.TemporaryDirectory() as folder:
        db = lancedb.connect(folder)
        table = db.create_table("documents", data=documents)
        return snapshot(table, judgments)


def report(batch):
    """Identify the judgments behind the aggregate change, in input order."""
    summary = calculate(batch)
    summary["changed_ranks"] = [
        {"query": i, "l2": left, "cosine": right}
        for i, (left, right) in enumerate(batch["ranks"], 1)
        if left != right
    ]
    return summary


if __name__ == "__main__":
    print(json.dumps(report(example()), indent=2))
