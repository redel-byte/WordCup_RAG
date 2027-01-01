"""Small CLI: index, ask, or evaluate the regulations RAG."""
import argparse
import asyncio
import json
from pathlib import Path
from wordcup_rag.config.settings import CHROMA_DB, COLLECTION_NAME, PDF_PATH, TOP_K, MAX_COSINE_DISTANCE


def main(argv=None):
    parser = argparse.ArgumentParser(prog="wordcup-rag")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("index", "ask", "evaluate"):
        command = commands.add_parser(name)
        command.add_argument("--db", type=Path, default=CHROMA_DB)
        command.add_argument("--collection", default=COLLECTION_NAME)
        if name == "index":
            command.add_argument("--pdf", type=Path, default=PDF_PATH)
        else:
            command.add_argument("--top-k", type=int, default=TOP_K)
            command.add_argument("--max-distance", type=float, default=MAX_COSINE_DISTANCE)
        if name == "ask":
            command.add_argument("question")
            command.add_argument("--json", action="store_true")
        elif name == "evaluate":
            command.add_argument("--output", type=Path, default=Path("reports/evaluation"))
            command.add_argument("--limit", type=int, default=None)
            command.add_argument("--retrieval-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "index":
            from wordcup_rag.ingestion.indexing import index_pdf
            store = index_pdf(args.pdf, args.db, args.collection)
            print(f"Indexed documents: {len(store.get(include=[])['ids'])}")
        else:
            if args.top_k < 1:
                parser.error("--top-k must be at least 1")
            from wordcup_rag.embeddings.embedding_model import create_embeddings
            from wordcup_rag.retrieval.vector_store import load_chroma_db
            embeddings = create_embeddings()
            store = load_chroma_db(args.db, args.collection, embeddings)
            if args.command == "ask":
                from wordcup_rag.pipelines.rag_chain import ask_with_context, render_answer
                result = ask_with_context(args.question, args.top_k, vector_store=store,
                                           max_distance=args.max_distance)
                print(json.dumps(result, indent=2, ensure_ascii=False) if args.json else render_answer(result))
            else:
                from wordcup_rag.evaluation.dataset import load_cases
                from wordcup_rag.evaluation.evaluator import evaluate_rag
                cases = load_cases()
                if args.limit is not None:
                    if args.limit < 1:
                        parser.error("--limit must be at least 1")
                    cases = cases[:args.limit]
                report = asyncio.run(evaluate_rag(
                    store, embeddings, cases=cases, top_k=args.top_k,
                    output_dir=args.output, max_distance=args.max_distance,
                    retrieval_only=args.retrieval_only))
                print(json.dumps(report["summary"], indent=2))
                print(f"Report: {args.output / 'report.md'}")
    except Exception as exc:
        # Provider exception payloads may contain sensitive configuration.
        status = getattr(exc, "status_code", None)
        parser.exit(1, f"{type(exc).__name__}" + (f" (HTTP {status})" if status else "")
                    + ": command failed. Check local configuration and the evaluation report.\n")
