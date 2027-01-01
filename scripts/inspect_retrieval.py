"""Reproducible, local-only corpus/retrieval study. Run from repository root."""
import json
from pathlib import Path
from statistics import mean
import importlib.metadata

from wordcup_rag.config.settings import PDF_PATH, EMBEDDING_MODEL_NAME
from wordcup_rag.embeddings.embedding_model import create_embeddings
from wordcup_rag.retrieval.vector_store import load_chroma_db
from wordcup_rag.ingestion.preprocessing import prepare_paragraphs, prepare_pdf
from wordcup_rag.ingestion.chunking import chunk_paragraphs
from wordcup_rag.evaluation.dataset import load_cases
from wordcup_rag.evaluation.evaluator import retrieval_metrics


def main():
    embeddings = create_embeddings()
    store = load_chroma_db(embeddings=embeddings)
    configuration = store._collection.configuration
    if configuration["hnsw"]["space"] != "cosine":
        raise ValueError("Existing collection is not cosine; index a fresh collection")
    cases = load_cases()
    raw = [(case, store.similarity_search_with_score(case["user_input"], k=10)) for case in cases]
    comparisons = []
    for k in (3, 5, 8):
        for threshold in (None, 0.2, 0.25, 0.3):
            metrics, accepted_negatives, rejected_positives = [], 0, 0
            for case, matches in raw:
                selected = [(d, s) for d, s in matches[:k] if threshold is None or s <= threshold]
                if case["answerable"]:
                    metrics.append(retrieval_metrics(case, [d.metadata for d, _ in selected]))
                    rejected_positives += not selected
                else:
                    accepted_negatives += bool(selected)
            comparisons.append(dict(
                top_k=k, threshold=threshold,
                annotated_clause_recall=mean(m["annotated_clause_recall"] for m in metrics),
                annotated_chunk_precision=mean(m["annotated_chunk_precision"] for m in metrics),
                positive_questions_without_context=rejected_positives,
                negative_questions_with_context=accepted_negatives,
            ))
    report = {
        "metric_convention": "cosine distance, lower is closer; keep distance <= threshold",
        "collection_configuration": configuration,
        "development_cases": len(cases),
        "warning": "Development calibration on the benchmark, not held-out validation. Gold clauses are not exhaustive relevance labels.",
        "comparisons": comparisons,
        "decision": "Default top_k=5 is a compromise between clause coverage and noise. Distance <=0.25 rejects the three development negatives; inspect lost support on multi-clause questions. LLM must still reject insufficient evidence.",
        "examples": [{"id": c["id"], "question": c["user_input"], "answerable": c["answerable"],
                      "matches": [{"distance": float(s), "metadata": d.metadata, "text": d.page_content} for d, s in m]}
                     for c, m in raw],
    }
    docs = prepare_paragraphs(PDF_PATH)
    chunks = chunk_paragraphs(docs)
    assert {d.metadata["article_number"] for d in chunks} == set(range(1, 53))
    assert all(8 <= d.metadata["page"] <= d.metadata["page_end"] <= 72 for d in chunks)
    lengths = [d.metadata["token_count"] for d in chunks]
    vector = embeddings.embed_query(cases[0]["user_input"])
    passage_vector = embeddings.embed_documents([chunks[0].page_content])[0]
    assert len(vector) == len(passage_vector) == 384
    assert max(lengths) <= 384
    raw_sample = prepare_pdf(PDF_PATH)[0]
    cache_ref = Path.home() / ".cache/huggingface/hub/models--BAAI--bge-small-en-v1.5/refs/main"
    report["corpus_audit"] = dict(
        cached_model_revision=cache_ref.read_text().strip() if cache_ref.exists() else "not available",
        raw_page_sample=raw_sample.page_content[:450], cleaned_clause_sample=docs[0].page_content,
        vector_norm=sum(x*x for x in vector) ** 0.5,
        source=PDF_PATH.name, articles=52, clause_documents=len(docs), chunks=len(chunks),
        min_tokens=min(lengths), max_tokens=max(lengths), mean_tokens=mean(lengths),
        embedding_dimension=len(vector), query_vector_type=type(vector[0]).__name__,
        model=EMBEDDING_MODEL_NAME,
        package_versions={name: importlib.metadata.version(name) for name in
                          ("sentence-transformers", "transformers", "langchain-chroma", "ragas")},
        boundary_examples=[{"text": d.page_content, "metadata": d.metadata} for d in chunks[:3]],
    )
    Path("reports").mkdir(exist_ok=True)
    Path("reports/retrieval_study.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"comparisons": comparisons, "audit": {k:v for k,v in report["corpus_audit"].items() if k!='boundary_examples'}}, indent=2))


if __name__ == "__main__":
    main()
