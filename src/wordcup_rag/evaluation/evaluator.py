"""Evaluate live RAG traces; unavailable metrics remain null, never invented."""
import asyncio
import hashlib
import importlib.metadata
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from statistics import mean

from wordcup_rag.config.settings import PDF_PATH, EMBEDDING_MODEL_NAME, TOP_K, MAX_COSINE_DISTANCE, REFUSAL_MESSAGE, PROJECT_ROOT
from wordcup_rag.evaluation.dataset import load_cases
from wordcup_rag.evaluation.metrics import METRIC_NAMES, build_metrics, create_judge, metric_arguments
from wordcup_rag.pipelines.rag_chain import ask_with_context
from wordcup_rag.retrieval.retriever import search_with_scores


def error_label(exc):
    # Do not persist provider payloads or credentials in reports.
    status = getattr(exc, "status_code", None)
    return type(exc).__name__ + (f" (HTTP {status})" if status else "")


def retrieval_metrics(case, metadata):
    expected = set(case["clauses"])
    if not expected:
        return {"annotated_clause_recall": None, "annotated_chunk_precision": None}
    found = {m.get("paragraph_number") for m in metadata}
    return {
        "annotated_clause_recall": len(expected & found) / len(expected),
        "annotated_chunk_precision": (sum(m.get("paragraph_number") in expected for m in metadata)
                                      / len(metadata) if metadata else 0.0),
    }


def summarize(rows):
    names = [*METRIC_NAMES, "annotated_clause_recall", "annotated_chunk_precision"]
    return {name: {
        "mean": mean(values) if values else None,
        "scored_cases": len(values),
        "unscored_cases": len(rows) - len(values),
    } for name in names
      for values in [[row["scores"][name] for row in rows
                      if row["scores"].get(name) is not None]]}


def save_report(report, output_dir):
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "results.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    lines = ["# RAG evaluation", "", "Configuration:",
             "```json", json.dumps(report["configuration"], indent=2), "```", "",
             "Null means unavailable or not applicable; it is not a score of zero.", "",
             "| Metric | Mean | Scored cases | Unscored cases |",
             "|---|---:|---:|---:|"]
    for name, item in report["summary"].items():
        value = f"{item['mean']:.3f}" if item["mean"] is not None else "unavailable"
        lines.append(f"| {name} | {value} | {item['scored_cases']} | {item['unscored_cases']} |")
    lines += ["", "## Per-case inspection"]
    for row in report["cases"]:
        lines += ["", f"### Case {row['id']}: {row['user_input']}",
                  f"Expected answer: {row['reference']}",
                  f"Response: {row.get('answer') or 'unavailable'}",
                  f"Refused: {row.get('refused')}; answerable: {row['answerable']}",
                  f"Inspection flags: {', '.join(row['flags']) or 'none detected automatically'}",
                  "Retrieved PDF references: " + json.dumps(row["retrieved_metadata"]),
                  "Metric availability/errors: " + json.dumps(row["metric_status"])]
    lines += ["", "## Limits and next steps",
              "- This small benchmark is diagnostic, not an unbiased estimate of general performance.",
              "- Gold answers and clause/page annotations require human review against the PDF.",
              "- Ragas uses an LLM judge; schema failures, rate limits and provider access can leave scores unavailable.",
              "- The same model may generate and judge answers; use RAGAS_JUDGE_MODEL for a separate judge and compare judgments.",
              "- Refusal cases are analyzed separately; ordinary retrieval/relevancy metrics are not meaningful for them.",
              "- A source-ID check verifies provenance, not whether a passage truly entails a claim. Review flagged cases manually.",
              "- Page ranges are inherited from parent clauses, not exact subchunk localization.",
              "- Similarity/threshold tuning on these cases is development calibration; add held-out cases before claiming generalization."]
    (directory / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


async def evaluate_rag(vector_store, embeddings, *, cases=None, top_k=TOP_K,
                       output_dir="reports/evaluation", judge_metrics=True,
                       answer_fn=None, max_distance=MAX_COSINE_DISTANCE, metric_timeout=90,
                       retrieval_only=False):
    """Sequential requests limit rate pressure. Saves progress after every case.

    In notebooks: report = await evaluate_rag(vector_store, embeddings).
    answer_fn and metric implementations are replaceable in offline tests.
    """
    load_dotenv(PROJECT_ROOT / ".env")
    cases = load_cases() if cases is None else cases
    if not cases:
        raise ValueError("Evaluation needs at least one case")
    answer_fn = answer_fn or ask_with_context
    collection_name = getattr(getattr(vector_store, "_collection", None), "name", None)
    if not isinstance(collection_name, str):
        collection_name = None
    if collection_name is not None:
        actual_space = vector_store._collection.configuration["hnsw"]["space"]
        if actual_space != "cosine":
            raise ValueError("Evaluation expects the cosine collection. Reopen the configured index first.")
    report = {
        "configuration": {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "ragas_version": importlib.metadata.version("ragas"),
            "collection_name": collection_name,
            "distance": "cosine",
            "pdf_sha256": hashlib.sha256(PDF_PATH.read_bytes()).hexdigest(),
            "embedding_model": EMBEDDING_MODEL_NAME,
            "dataset_sha256": hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest(),
            "generation_model": os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
            "judge_model": os.getenv("RAGAS_JUDGE_MODEL", os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")),
            "top_k": top_k, "max_cosine_distance": max_distance,
            "judge_metrics_requested": judge_metrics and not retrieval_only,
            "retrieval_only": retrieval_only, "case_count": len(cases),
        }, "cases": [], "summary": {},
    }
    metrics = None
    generation_blocked = None
    judge_blocked = None
    for case in cases:
        row = dict(case, answer=None, refused=None, sources=[], retrieved_contexts=[],
                   retrieved_metadata=[], distances=[], flags=[],
                   scores={name: None for name in METRIC_NAMES}, metric_status={})
        try:
            if retrieval_only:
                matches = await asyncio.to_thread(search_with_scores, vector_store,
                                                   case["user_input"], top_k, max_distance)
                trace = dict(answer=None, refused=None, sources=[],
                             retrieved_contexts=[d.page_content for d, _ in matches],
                             retrieved_metadata=[d.metadata for d, _ in matches],
                             distances=[s for _, s in matches])
            elif generation_blocked:
                raise RuntimeError(generation_blocked)
            else:
                trace = await asyncio.to_thread(answer_fn, case["user_input"], top_k,
                                                 vector_store=vector_store, max_distance=max_distance)
            row.update({key: trace[key] for key in ("answer", "refused", "sources",
                        "retrieved_contexts", "retrieved_metadata", "distances")})
        except Exception as exc:
            row["flags"].append("generation_unavailable")
            row["generation_error"] = generation_blocked or error_label(exc)
            if getattr(exc, "status_code", None) in (401, 403, 404):
                generation_blocked = error_label(exc)
                if getattr(exc, "status_code", None) in (401, 403):
                    judge_blocked = "shared Groq credential unavailable: " + generation_blocked
            matches = await asyncio.to_thread(search_with_scores, vector_store,
                                               case["user_input"], top_k, max_distance)
            row.update(retrieved_contexts=[d.page_content for d, _ in matches],
                       retrieved_metadata=[d.metadata for d, _ in matches],
                       distances=[s for _, s in matches])
            if not matches:
                row.update(answer=REFUSAL_MESSAGE, refused=True)
                row["flags"].remove("generation_unavailable")
                row.pop("generation_error", None)
        row["scores"].update(retrieval_metrics(case, row["retrieved_metadata"]))
        if case["answerable"] and row["scores"]["annotated_clause_recall"] != 1:
            row["flags"].append("retrieval_missed_gold_clauses")
        if case["answerable"] and row["refused"]:
            row["flags"].append("false_refusal")
        if not case["answerable"] and row["refused"] is False:
            row["flags"].append("answered_out_of_corpus")
        if row["refused"] and row["sources"]:
            row["flags"].append("refusal_has_sources")
        if case["answerable"] and row["sources"]:
            if any(s.get("article_number") not in case["articles"] for s in row["sources"]):
                row["flags"].append("source_article_requires_review")
        for name in METRIC_NAMES:
            reason = None
            if not judge_metrics or retrieval_only:
                reason = "disabled: retrieval-only run"
            elif row["answer"] is None and name not in ("context_precision", "context_recall"):
                reason = "generation unavailable"
            elif not case["answerable"]:
                reason = "not applicable: out-of-corpus refusal case; inspect response manually"
            elif row["refused"] and name in ("faithfulness", "answer_relevancy", "answer_correctness"):
                reason = "not applicable: refused response; false refusal is tracked separately"
            elif not row["retrieved_contexts"] and name in ("context_precision", "context_recall", "faithfulness"):
                reason = "no retrieved context"
            elif judge_blocked:
                reason = judge_blocked
            if reason:
                row["metric_status"][name] = reason
                continue
            try:
                if metrics is None:
                    metrics = build_metrics(create_judge(), embeddings)
                score = await asyncio.wait_for(metrics[name].ascore(
                    **metric_arguments(name, case, row)), timeout=metric_timeout)
                value = float(score.value)
                row["scores"][name] = value if math.isfinite(value) else None
                row["metric_status"][name] = "scored" if math.isfinite(value) else "undefined: no scorable claims"
            except Exception as exc:
                row["metric_status"][name] = error_label(exc)
                if getattr(exc, "status_code", None) in (401, 403, 404):
                    judge_blocked = error_label(exc)
        if row["scores"].get("faithfulness") is not None and row["scores"]["faithfulness"] < 1:
            row["flags"].append("possible_unsupported_claims")
        report["cases"].append(row)
        report["summary"] = summarize(report["cases"])
        save_report(report, output_dir)
    return report
