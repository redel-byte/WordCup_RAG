from groq import NotFoundError

from wordcup_rag.generation.prompts import format_context, prompt
from wordcup_rag.generation.llm import create_llm
from wordcup_rag.retrieval.vector_store import load_chroma_db
from wordcup_rag.retrieval.retriever import search_articles


def ask(question: str, top_k: int = 5, *, vector_store=None):
    if not question.strip():
        raise ValueError("Question cannot be empty")
    if vector_store is None:
        vector_store = load_chroma_db()
    documents = search_articles(vector_store, question, top_k=top_k)
    if not documents:
        return "The provided documents do not contain sufficient information to answer this question."
    llm = create_llm()
    try:
        response = (prompt | llm).invoke({
            "context": format_context(documents),
            "question": question,
        })
    except NotFoundError as exc:
        raise RuntimeError(
            f"Groq cannot access model '{llm.model_name}'. Set GROQ_MODEL to a "
            "model available to your account, then retry."
        ) from exc
    return response.content
