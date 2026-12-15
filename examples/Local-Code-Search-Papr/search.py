"""Local code search smoke test (not a quality benchmark).
pip install "fastembed>=0.10.0" "onnxruntime>=1.23" "lancedb" numpy
"""
import os
from tempfile import TemporaryDirectory

import numpy as np
from fastembed import TextEmbedding
import lancedb

# Instruction for natural-language questions only. Never prefix source text.
prefix = "Instruct: Given a code search query about a repository, retrieve the source code file that must be read or edited\nQuery:"
code = [
    "def window(xs, n): return [xs[i:i+n] for i in range(0, len(xs), n)]",
    "def flip(items): return items[::-1]",
    "def ordered_unique(xs): return list(dict.fromkeys(xs))",
    "def flatten(xss): return [x for xs in xss for x in xs]",
]
questions = [
    "Split a sequence into batches of four",
    "Reverse a list",
    "Remove duplicates without changing order",
    "Turn nested lists into a single list",
]
# Default: first run downloads ~1.1 GB. For offline runs set PAPR_MODEL_DIR
# to a local snapshot with the tokenizer, config and onnx/model_quantized.onnx.
local = os.getenv("PAPR_MODEL_DIR")
model = TextEmbedding(
    "papr-ai/papr-embed-code-1-0.6b-Q",
    **({"specific_model_path": local} if local else {}),
)
docs = np.stack(list(model.passage_embed(code)))
queries = np.stack(list(model.query_embed([prefix + text for text in questions])))
assert docs.shape == queries.shape == (4, 1024)
for vectors in (docs, queries):
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5)
expected = np.argmax(queries @ docs.T, axis=1).tolist()
found = []

with TemporaryDirectory() as folder:
    db = lancedb.connect(folder)
    table = db.create_table("functions", data=[
        {"id": i, "code": text, "vector": docs[i].tolist()}
        for i, text in enumerate(code)
    ])
    for query in queries:
        hit = table.search(query).distance_type("cosine").limit(1).to_list()[0]
        found.append(hit["id"])

for text, idx in zip(questions, found):
    print(text, "->", code[idx])
assert found == expected, (found, expected)
print("Top-1 agrees with exact cosine. Intended matches:", sum(i == j for i, j in enumerate(found)), "/ 4")
