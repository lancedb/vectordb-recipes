# Would switching from L2 to cosine improve retrieval?

Run the same six labeled queries against a local LanceDB table using two
distance metrics. Cosine improves the average score, but it also moves
one correct answer down a place. Look at `changed_ranks` to see which one.

## Run the comparison

From this directory, use Python 3.11+ in a fresh virtual environment.
[compare.py](compare.py) creates a temporary table of five synthetic
vectors. You don't need an embedding model or an API key.

```sh
python -m pip install -r requirements.txt
python compare.py
python -m unittest -v test
```

| Metric | Rank of the expected document for queries 1–6 | MRR@3 |
| --- | --- | ---: |
| L2 | 0, 0, 1, 1, 1, 1 | 0.6667 |
| Cosine | 1, 1, 2, 1, 1, 1 | 0.9167 |

Each query scores 1, 1/2 or 1/3 according to where the expected document
appears in the first three hits. A miss scores 0. Mean reciprocal rank at
three (MRR@3) averages those scores.

- For query 1, `[1, 0]`, document `a` points in exactly the same direction
  but has length four. Cosine ranks it first. L2 puts three other documents closer.
- For query 3, `[0.9, 0.01]`, document `b` is closest by L2. Cosine favors
  the direction of `a` and pushes `b` down to second.

## Save the ranks and score them offline

To keep the search results, run this Python snippet **instead of**
`python compare.py`. The JSON holds one `[l2_rank, cosine_rank]` pair per
query, in input order. It omits document IDs, text and vectors.

```python
import json
from compare import example

with open("ranks.json", "x", encoding="utf-8") as f:
    json.dump(example(), f)
```

Later, run this beside `compare.py` and `score.py` with Python alone.
It reads the saved pairs without opening a table or repeating any search.

```python
import json
from compare import report

with open("ranks.json", encoding="utf-8") as f:
    print(json.dumps(report(json.load(f)), indent=2))
```

For your own data, import `snapshot` from `compare` and replace `example()`
with `snapshot(table, judgments)`. Supply a fixed, unindexed table with a
unique `id` and a nonzero `vector` per row. Each judgment is a
`(query_vector, expected_id)` pair. Use nonzero query vectors of the same
dimension. A vector index needs its own matching metric. If all vectors
have unit length, expect the same ordering apart from ties and rounding.

## How much could the result vary?

The mean change is **+0.25**. [score.py](score.py) resamples whole query
pairs with replacement 10,000 times and reports the 2.5th and 97.5th
percentiles of the mean changes. Keeping each pair together preserves
the comparison on the same query.

The interval spans zero. Six synthetic queries can't establish which
metric will work better for your data. Use representative, independent
queries. If queries cluster by session, resample whole sessions together
and retain the grouping separately. The saved pairs alone omit that context.
