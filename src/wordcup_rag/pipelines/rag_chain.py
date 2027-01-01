"""Retrieve once; retain the exact contexts and validate cited chunk IDs."""
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from wordcup_rag.config.settings import REFUSAL_MESSAGE, SYSTEM_PROMPT, TOP_K, MAX_COSINE_DISTANCE
from wordcup_rag.generation.llm import create_llm
from wordcup_rag.retrieval.vector_store import load_chroma_db
from wordcup_rag.retrieval.retriever import search_with_scores


class GroundedAnswer(BaseModel):
    can_answer: bool = Field(description="False if the contexts do not answer the question")
    answer: str = Field(description="Answer text, without a Sources section")
    context_ids: list[int] = Field(description="Only the IDs of passages actually supporting the answer")


structured_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT.split("Response format:")[0] +
     "\nReturn the required structured output. Do not write a Sources section "
     "in answer. Cite supporting passages using context_ids. If evidence is "
     "insufficient, set can_answer=false and context_ids=[].\nContext:\n{context}"),
    ("human", "{question}"),
])


def ask_with_context(question: str, top_k: int = TOP_K, *, vector_store=None,
                     llm=None, max_distance=MAX_COSINE_DISTANCE):
    if not question.strip() or top_k < 1:
        raise ValueError("Provide a nonempty question and top_k >= 1")
    if vector_store is None:
        vector_store = load_chroma_db()
    matches = search_with_scores(vector_store, question, top_k, max_distance)
    documents = [doc for doc, _ in matches]
    result = {
        "question": question, "answer": REFUSAL_MESSAGE, "refused": True,
        "sources": [], "retrieved_contexts": [d.page_content for d in documents],
        "retrieved_metadata": [d.metadata for d in documents],
        "distances": [distance for _, distance in matches],
    }
    if not documents:
        return result
    context = "\n\n".join(
        f"[Context {i}] Metadata: {doc.metadata}\n{doc.page_content}"
        for i, doc in enumerate(documents, start=1)
    )
    if llm is None:
        llm = create_llm()
    output = (structured_prompt | llm.with_structured_output(GroundedAnswer)).invoke(
        {"question": question, "context": context})
    if not isinstance(output, GroundedAnswer):
        output = GroundedAnswer.model_validate(output)
    ids = list(dict.fromkeys(output.context_ids))
    if (not output.can_answer or not output.answer.strip() or output.answer.strip() == REFUSAL_MESSAGE or not ids
            or any(i < 1 or i > len(documents) for i in ids)):
        return result
    result.update(answer=output.answer.strip(), refused=False,
                  sources=[dict(documents[i - 1].metadata, context_id=i) for i in ids])
    return result


def render_answer(result: dict) -> str:
    if result["refused"]:
        return REFUSAL_MESSAGE
    sources = []
    for source in result["sources"]:
        page = str(source.get("page", "unknown"))
        if source.get("page_end") and source["page_end"] != source.get("page"):
            page += f"–{source['page_end']}"
        sources.append(f"- {source.get('source', 'PDF')}, article "
                       f"{source.get('article_number', '?')}, page(s) {page}")
    return result["answer"] + "\n\nSources:\n" + "\n".join(dict.fromkeys(sources))


def ask(question: str, top_k: int = TOP_K, *, vector_store=None, llm=None,
        max_distance=MAX_COSINE_DISTANCE):
    return render_answer(ask_with_context(question, top_k, vector_store=vector_store,
                                         llm=llm, max_distance=max_distance))
