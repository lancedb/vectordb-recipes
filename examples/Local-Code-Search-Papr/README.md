# Local code search

Search four Python functions without a service, API key, or persistent database. Run `python -m pip install "fastembed>=0.10.0" "onnxruntime>=1.23" lancedb numpy` and `python search.py`. The first run downloads approximately 1.1 GB of INT8 weights. To reuse an existing snapshot set `PAPR_MODEL_DIR` to the directory containing `onnx/model_quantized.onnx`, config and tokenizer files.

The query instruction applies only to questions. The script checks the database results against NumPy cosine scores; the four examples are a smoke test, not a benchmark. Use separate tables for different embedding models.
