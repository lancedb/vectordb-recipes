# Audit a LanceDB full-text upgrade at different retrieval depths

[Open the notebook](retrieval-budget.ipynb)

Would doubling the number of passages recover the sources that fell out of the top five? This recipe compares the same 300 questions before and after an upgrade and tracks the eight initial losses separately.

Run the cells in order with a Python 3 kernel. The notebook downloads two checksummed JSONL files (about 210 KB combined). To work offline, download [before.jsonl](https://raw.githubusercontent.com/danielfullsite/memora-checks/044c3b034e0cdb29975a0e43a4e60bd085660d4e/examples/lancedb-upgrade/before.jsonl) and [after.jsonl](https://raw.githubusercontent.com/danielfullsite/memora-checks/044c3b034e0cdb29975a0e43a4e60bd085660d4e/examples/lancedb-upgrade/after.jsonl) into your working directory first.

The notebook replays a single pair of saved runs. It measures retrieval, not generated answers. SQuAD 1.1 questions by Rajpurkar et al. and adapted rankings are shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See the notebook for the data source, scope and limitations.
