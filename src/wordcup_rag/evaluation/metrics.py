"""Modern Ragas 0.4 metrics with the existing Groq/local-embedding workflow."""
import asyncio
import os
os.environ.setdefault("RAGAS_DO_NOT_TRACK", "true")
from dotenv import load_dotenv
from wordcup_rag.config.settings import PROJECT_ROOT

METRIC_NAMES = ("context_precision", "context_recall", "faithfulness",
                "answer_relevancy", "answer_correctness")


def create_judge():
    from openai import AsyncOpenAI
    from ragas.llms import llm_factory
    import instructor
    load_dotenv(PROJECT_ROOT / ".env")
    if not os.getenv("GROQ_API_KEY"):
        raise ValueError("GROQ_API_KEY is required for Ragas judge metrics")
    model = os.getenv("RAGAS_JUDGE_MODEL", os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"))
    # Ragas 0.4.4's Instructor adapter expects an OpenAI client here.
    # Requests still go to Groq; no OpenAI account/key is used.
    client = AsyncOpenAI(api_key=os.environ["GROQ_API_KEY"],
                         base_url="https://api.groq.com/openai/v1",
                         timeout=30, max_retries=0)
    return llm_factory(model, provider="openai", client=client,
                       mode=instructor.Mode.JSON, temperature=0, max_tokens=4096)


def build_metrics(judge, embeddings):
    from ragas.embeddings.base import BaseRagasEmbedding
    from ragas.metrics.collections import (
        ContextPrecision, ContextRecall, Faithfulness, AnswerRelevancy, AnswerCorrectness,
    )

    class LocalEmbeddings(BaseRagasEmbedding):
        def embed_text(self, text, **kwargs):
            return embeddings.embed_query(text)

        async def aembed_text(self, text, **kwargs):
            return await asyncio.to_thread(self.embed_text, text)

    local = LocalEmbeddings()
    return {
        "context_precision": ContextPrecision(llm=judge),
        "context_recall": ContextRecall(llm=judge),
        "faithfulness": Faithfulness(llm=judge),
        "answer_relevancy": AnswerRelevancy(llm=judge, embeddings=local),
        "answer_correctness": AnswerCorrectness(llm=judge, embeddings=local),
    }


def metric_arguments(name, case, trace):
    if name in ("context_precision", "context_recall"):
        return dict(user_input=case["user_input"], reference=case["reference"],
                    retrieved_contexts=trace["retrieved_contexts"])
    if name == "faithfulness":
        return dict(user_input=case["user_input"], response=trace["answer"],
                    retrieved_contexts=trace["retrieved_contexts"])
    if name == "answer_relevancy":
        return dict(user_input=case["user_input"], response=trace["answer"])
    return dict(user_input=case["user_input"], response=trace["answer"], reference=case["reference"])
