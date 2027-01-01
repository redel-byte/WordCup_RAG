# WorldCup regulations RAG

Ask English questions about the official FIFA World Cup 2026 regulations.
The corpus is `data/raw/FWC26regulationsEN.pdf`, restricted to physical pages
8–72 inclusive. RAG retrieves passages at question time; it does not fine-tune
or update the language model's weights. Answers depend on retrieval and evidence
quality, and the LLM can still make mistakes.

## Install and configure

Use Python 3.12+ and uv. From the repository root:

```powershell
uv sync --locked
Copy-Item .env.example .env
```

Edit `.env` locally with a valid Groq key. Never commit or paste it into chat.
The PDF must be available at the path above; the raw document is not downloaded
by this workflow. The first indexing run downloads BGE weights and its tokenizer.
Later runs can use the Hugging Face cache. A Groq key is needed for answers and
judge-based evaluation, not for indexing, retrieval studies, or offline tests.

## Run

```powershell
uv run wordcup-rag --help
uv run wordcup-rag index
uv run wordcup-rag ask "How often is the FIFA World Cup held?" --top-k 5
uv run wordcup-rag ask "What is Lionel Messi's annual club salary?" --top-k 5
uv run wordcup-rag evaluate --retrieval-only --output reports/evaluation_retrieval
uv run wordcup-rag evaluate --limit 3 --output reports/evaluation_smoke
uv run wordcup-rag evaluate --output reports/evaluation
uv run python -m unittest discover -s tests -v
uv run python scripts/inspect_retrieval.py
```

`python -m wordcup_rag` provides the same commands. `ask --json` exposes the
answer trace. `--max-distance` controls the cosine-distance cutoff; smaller
values are stricter. Default Top-K is 5 and the development cutoff is 0.25.
See `reports/retrieval_study.json` for the measured tradeoffs. This calibration
uses the development benchmark and needs a separate held-out test set.

The persistent index is under `storage/chroma_db`; collection name and paths are
in `src/wordcup_rag/config/settings.py`. `index` upserts deterministic IDs and
removes stale chunks for the indexed source. Repeating it does not duplicate the
corpus. `ask` opens the existing collection without reindexing. After changing
PDF/chunk settings, run `index` again. After changing embedding models/vector
dimensions or distance configuration, choose a fresh collection with
`--collection NAME` for both indexing and querying. Do not run indexing writers
concurrently. Existing collections are not automatically deleted.

## Pipeline and architecture

- `ingestion/document_loader.py`: PDF page extraction.
- `ingestion/preprocessing.py`: selected pages, running-header removal, numbered
  clauses, whole-article fallback, and source/page/article metadata.
- `ingestion/chunking.py`: token-bounded clause splitting; the title and special
  tokens count toward the 384-token maximum, with a 32-token overlap.
- `embeddings/embedding_model.py`: normalized BGE-small English vectors (384
  dimensions; model input window 512 tokens).
- `retrieval/vector_store.py`: persistent cosine Chroma storage, stable IDs,
  stale-source cleanup, and loading without creating empty collections.
- `retrieval/retriever.py`: Top-K similarity search and distance filtering.
- `pipelines/rag_chain.py`: one retrieval, structured answer/refusal, validated
  source IDs, and rendering. The model and database are replaceable in tests.
- `evaluation/`: manually annotated benchmark, modern Ragas metrics, trace capture,
  per-case errors, and JSON/Markdown reports.
- `cli.py`: index, ask, and evaluate commands.

No retained context short-circuits the model. If the model reports insufficient
evidence, the same refusal is returned without sources. Accepted source IDs must
refer to retrieved passages. That validates provenance, not factual entailment;
Ragas and human review are still needed. Page/page_end denote the parent clause
range; long subchunks do not yet have exact page-local offsets.

## Ragas evaluation

The project currently uses installed Ragas 0.4.4 and the modern
`ragas.metrics.collections` API. `evaluation/dataset.json` contains 15 English
questions, references, article/page/clause annotations, and answerability labels.
The notebook's evaluation section starts in retrieval-only mode; set
`RUN_LLM_EVALUATION = True` to generate answers and judge scores.

The generation model defaults to `openai/gpt-oss-20b`. Configure `GROQ_MODEL` and,
optionally, `RAGAS_JUDGE_MODEL` in `.env`. The judge also uses Groq; there is no
implicit OpenAI embedding/API dependency. Local BGE embeddings are reused for
semantic evaluation. Using one model for generation and judging can bias scores.

Reports contain `results.json` and `report.md`, configuration, scoring counts,
exact retrieved contexts, answers, references, failures and inspection flags.
Null means unavailable/not applicable; it is never silently converted to zero.
Authentication/rate/schema failures must be fixed before claiming live answer
quality. The current environment returned Groq HTTP 401 during validation.

Metric definitions, input requirements and interpretation are documented in
[docs/evaluation.md](docs/evaluation.md). Existing results are development evidence,
not a general accuracy guarantee. Review all gold annotations against the PDF.
