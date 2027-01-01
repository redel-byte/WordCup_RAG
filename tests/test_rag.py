"""Offline regression tests: no API key, model downloads, or provider calls."""
import asyncio
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.runnables import RunnableLambda
from wordcup_rag.config.settings import REFUSAL_MESSAGE
from wordcup_rag.pipelines.rag_chain import GroundedAnswer, ask_with_context, render_answer
from wordcup_rag.retrieval.retriever import search_with_scores


def document(text="A rule.", **metadata):
    return Document(page_content=text, metadata=dict(
        source="test.pdf", article_number=1, article_title="ARTICLE 1: RULE",
        paragraph_number="1.1", page=8, page_end=8, **metadata))


class FakeEmbeddings(Embeddings):
    def embed_documents(self, texts):
        return [[1.0, float(len(t) % 31) / 31, 0.5] for t in texts]

    def embed_query(self, text):
        return self.embed_documents([text])[0]


class RetrievalAndGenerationTests(unittest.TestCase):
    def test_cosine_threshold_boundary(self):
        store = Mock()
        store.similarity_search_with_score.return_value = [(document(), 0.2), (document(), 0.5), (document(), 0.51)]
        self.assertEqual(len(search_with_scores(store, "question", 3, 0.5)), 2)
        store.similarity_search_with_score.assert_called_once_with("question", k=3)

    def test_no_context_refuses_without_llm(self):
        store = Mock()
        store.similarity_search_with_score.return_value = []
        with patch("wordcup_rag.pipelines.rag_chain.create_llm") as create:
            result = ask_with_context("Unknown?", vector_store=store)
        create.assert_not_called()
        self.assertTrue(result["refused"])
        self.assertEqual(result["sources"], [])
        self.assertEqual(render_answer(result), REFUSAL_MESSAGE)

    def test_insufficient_context_uses_same_refusal(self):
        store = Mock()
        store.similarity_search_with_score.return_value = [(document(), 0.2)]
        llm = Mock()
        llm.with_structured_output.return_value = RunnableLambda(
            lambda _: GroundedAnswer(can_answer=False, answer="Cannot answer", context_ids=[]))
        result = ask_with_context("Weather?", vector_store=store, llm=llm)
        self.assertEqual(render_answer(result), REFUSAL_MESSAGE)
        self.assertEqual(result["sources"], [])

    def test_only_selected_sources_and_exact_trace(self):
        store = Mock()
        docs = [document("Rule one"), document("Rule two")]
        store.similarity_search_with_score.return_value = [(docs[0], 0.1), (docs[1], 0.2)]
        llm = Mock()
        llm.with_structured_output.return_value = RunnableLambda(
            lambda _: GroundedAnswer(can_answer=True, answer="Rule two.", context_ids=[2, 2]))
        result = ask_with_context("Rule?", top_k=2, vector_store=store, llm=llm)
        self.assertFalse(result["refused"])
        self.assertEqual([s["context_id"] for s in result["sources"]], [2])
        self.assertEqual(result["retrieved_contexts"], ["Rule one", "Rule two"])
        self.assertEqual(store.similarity_search_with_score.call_count, 1)

    def test_invalid_source_id_refuses(self):
        store = Mock()
        store.similarity_search_with_score.return_value = [(document(), 0.1)]
        llm = Mock()
        llm.with_structured_output.return_value = RunnableLambda(
            lambda _: GroundedAnswer(can_answer=True, answer="Rule", context_ids=[99]))
        self.assertTrue(ask_with_context("Rule?", vector_store=store, llm=llm)["refused"])

    def test_invalid_arguments(self):
        for q, k in [("", 3), ("Question", 0)]:
            with self.assertRaises(ValueError):
                ask_with_context(q, top_k=k, vector_store=Mock())


class IngestionTests(unittest.TestCase):
    def test_page_range_and_metadata(self):
        from wordcup_rag.ingestion.preprocessing import prepare_pdf
        pages = [Document(page_content=f"{i}\nText.", metadata={"page_label": str(i)}) for i in range(1, 99)]
        with patch("wordcup_rag.ingestion.preprocessing.load_pdf_pages", return_value=pages):
            docs = prepare_pdf(Path("test.pdf"))
        self.assertEqual(len(docs), 65)
        self.assertEqual({d.metadata["physical_page"] for d in docs}, set(range(8, 73)))
        self.assertEqual(docs[0].metadata["source"], "test.pdf")

    def test_unnumbered_article_is_retained(self):
        from wordcup_rag.ingestion.preprocessing import prepare_paragraphs
        page = Document(page_content="ARTICLE 1: FIRST\n1.1 Rule.\nARTICLE 2: SECOND\nUnnumbered rule.",
                        metadata={"physical_page": 8})
        with patch("wordcup_rag.ingestion.preprocessing.prepare_pdf", return_value=[page]):
            docs = prepare_paragraphs(Path("test.pdf"))
        self.assertEqual([d.metadata["article_number"] for d in docs], [1, 2])
        self.assertEqual(docs[1].page_content, "Unnumbered rule.")

    def test_chunking_token_budget_and_metadata(self):
        from tokenizers import Tokenizer, models, pre_tokenizers
        from transformers import PreTrainedTokenizerFast
        from wordcup_rag.ingestion.chunking import chunk_paragraphs
        backend = Tokenizer(models.WordLevel({"[UNK]": 0}, unk_token="[UNK]"))
        backend.pre_tokenizer = pre_tokenizers.Whitespace()
        tokenizer = PreTrainedTokenizerFast(tokenizer_object=backend, unk_token="[UNK]", model_max_length=512)
        doc = document("1.1 " + "Rule sentence. " * 300)
        with patch("wordcup_rag.ingestion.chunking.AutoTokenizer.from_pretrained", return_value=tokenizer):
            chunks = chunk_paragraphs([doc])
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(tokenizer.encode(c.page_content)) <= 384 for c in chunks))
        self.assertTrue(all(c.metadata["source"] == "test.pdf" for c in chunks))
        self.assertTrue(all(c.page_content.startswith("ARTICLE 1: RULE") for c in chunks))


class PersistenceTests(unittest.TestCase):
    def test_dedup_stale_cleanup_and_new_process(self):
        from wordcup_rag.retrieval.vector_store import create_vector_store
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
            docs = [document("Rule one."), document("Rule two.")]
            store = create_vector_store(docs, FakeEmbeddings(), Path(directory), "offline_test")
            before = set(store.get(include=[])["ids"])
            store = create_vector_store(docs, FakeEmbeddings(), Path(directory), "offline_test")
            self.assertEqual(set(store.get(include=[])["ids"]), before)
            code = """
import sys
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
class E(Embeddings):
    def embed_documents(self,texts): return [[1.,float(len(t)%31)/31,.5] for t in texts]
    def embed_query(self,text): return self.embed_documents([text])[0]
s=Chroma(collection_name='offline_test',persist_directory=sys.argv[1],embedding_function=E(),create_collection_if_not_exists=False)
assert len(s.get()['ids'])==2
r=s.similarity_search('Rule one',k=1)
assert r and r[0].metadata['page']==8 and r[0].metadata['source']=='test.pdf'
"""
            subprocess.run([sys.executable, "-c", code, directory], check=True, timeout=60)
            store = create_vector_store(docs[:1], FakeEmbeddings(), Path(directory), "offline_test")
            self.assertEqual(len(store.get(include=[])["ids"]), 1)


class EvaluationTests(unittest.TestCase):
    def test_retrieval_only_never_calls_answer_function(self):
        from wordcup_rag.evaluation.evaluator import evaluate_rag
        store = Mock()
        store.similarity_search_with_score.return_value = [(document(), 0.2)]
        case = {"id": 1, "user_input": "Rule?", "reference": "A rule.", "clauses": ["1.1"],
                "articles": [1], "pages": [8], "answerable": True}
        answer_fn = Mock(side_effect=AssertionError("No LLM calls allowed"))
        with tempfile.TemporaryDirectory() as directory:
            report = asyncio.run(evaluate_rag(store, FakeEmbeddings(), cases=[case],
                              output_dir=directory, retrieval_only=True, answer_fn=answer_fn))
            self.assertTrue((Path(directory) / "report.md").exists())
        answer_fn.assert_not_called()
        self.assertEqual(report["summary"]["annotated_clause_recall"]["mean"], 1)
        self.assertIsNone(report["summary"]["faithfulness"]["mean"])

    def test_ragas_modern_metrics_construct_without_network(self):
        import os
        from wordcup_rag.evaluation.metrics import create_judge, build_metrics, METRIC_NAMES
        with patch.dict(os.environ, {"GROQ_API_KEY": "offline-test-key"}):
            metrics = build_metrics(create_judge(), FakeEmbeddings())
        self.assertEqual(set(metrics), set(METRIC_NAMES))

    def test_ragas_context_recall_scores_offline_fixture(self):
        import os
        from unittest.mock import AsyncMock
        from wordcup_rag.evaluation.metrics import create_judge, build_metrics
        from ragas.metrics.collections.context_recall.util import ContextRecallOutput, ContextRecallClassification
        with patch.dict(os.environ, {"GROQ_API_KEY": "offline-test-key"}):
            judge = create_judge()
        classification = ContextRecallOutput(classifications=[ContextRecallClassification(
            statement="Every four years.", reason="Offline test fixture", attributed=1)])
        with patch.object(judge, "agenerate", new=AsyncMock(return_value=classification)):
            metric = build_metrics(judge, FakeEmbeddings())["context_recall"]
            result = asyncio.run(metric.ascore(user_input="How often?", reference="Every four years.",
                                              retrieved_contexts=["The World Cup is held every four years."]))
        self.assertEqual(result.value, 1.0)

    def test_undefined_scores_not_counted_as_zero(self):
        from wordcup_rag.evaluation.evaluator import summarize
        scores = summarize([{"scores": {"faithfulness": None}}, {"scores": {"faithfulness": 1.0}}])
        self.assertEqual(scores["faithfulness"]["mean"], 1.0)
        self.assertEqual(scores["faithfulness"]["scored_cases"], 1)

    def test_dataset_has_fifteen_cases_and_three_out_of_corpus(self):
        from wordcup_rag.evaluation.dataset import load_cases
        cases = load_cases()
        self.assertEqual(len(cases), 15)
        self.assertEqual(sum(not c["answerable"] for c in cases), 3)


class CLITests(unittest.TestCase):
    def test_cli_documented_answer_and_out_of_corpus_refusal(self):
        import contextlib
        import io
        from wordcup_rag.cli import main
        store = Mock()
        llm = Mock()
        llm.with_structured_output.return_value = RunnableLambda(
            lambda _: GroundedAnswer(can_answer=True, answer="Every four years.", context_ids=[1]))
        with patch("wordcup_rag.embeddings.embedding_model.create_embeddings", return_value=FakeEmbeddings()), \
             patch("wordcup_rag.retrieval.vector_store.load_chroma_db", return_value=store), \
             patch("wordcup_rag.pipelines.rag_chain.create_llm", return_value=llm) as factory:
            store.similarity_search_with_score.return_value = [(document("The World Cup is held every four years."), 0.1)]
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                main(["ask", "How often is the World Cup held?"])
            self.assertIn("Every four years.", output.getvalue())
            self.assertIn("Sources:", output.getvalue())
            factory.reset_mock()
            store.similarity_search_with_score.return_value = [(document(), 0.9)]
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                main(["ask", "What is Messi's salary?"])
            self.assertEqual(output.getvalue().strip(), REFUSAL_MESSAGE)
            factory.assert_not_called()

    def test_module_entrypoint_help(self):
        result = subprocess.run([sys.executable, "-m", "wordcup_rag", "--help"],
                                check=True, capture_output=True, text=True, timeout=20)
        self.assertIn("evaluate", result.stdout)


if __name__ == "__main__":
    unittest.main()
