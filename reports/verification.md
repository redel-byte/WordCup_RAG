# Verification evidence

- `python -m unittest discover -s tests -v`: 17 tests passed (18.240 s).
- Tests use deterministic doubles/local tokenizers and no API keys or downloads.
- A real temporary Chroma collection is written, reinserted without duplication,
  reopened and queried in a separate Python process, then checked for stale-ID cleanup.
- A modern Ragas ContextRecall metric is executed against a deterministic judge fixture;
  that unit-test value is not reported as a live benchmark score.
- The real English PDF audit covers 52 articles, 215 clause/fallback documents and
  222 token-bounded chunks; maximum 382 tokens, BGE vector dimension 384.
- The real cosine collection is fifa_regulations_clauses_cosine_v2.
- `uv --no-cache lock --check --offline --python .venv/Scripts/python.exe` passed:
  178 packages resolved. This validates lock consistency, not a fresh environment install.
- Both `wordcup-rag --help` and `python -m wordcup_rag --help` work.
- Real retrieval comparisons: reports/retrieval_study.json.
- Fifteen-case end-to-end evaluation attempt: reports/evaluation/report.md.
- Three out-of-corpus cases refuse without sources or an LLM call at the calibrated cutoff.
- Positive live answers and all five LLM-judged Ragas benchmark metrics remain
  unavailable because the configured Groq credential returned HTTP 401.
- No live answer-quality score is invented. Update the local .env credential and
  rerun `wordcup-rag evaluate`, then validate the CLI documented-answer demo.

- Final notebook smoke run: all 13 non-magic Python cells executed successfully,
  including a 15-case retrieval-only evaluation, with no Groq calls.
