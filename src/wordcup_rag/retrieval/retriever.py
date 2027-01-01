"""Cosine-distance retrieval: smaller scores indicate closer passages."""
from wordcup_rag.config.settings import TOP_K, MAX_COSINE_DISTANCE


def search_with_scores(vector_store, query: str, top_k: int = TOP_K,
                       max_distance=MAX_COSINE_DISTANCE):
    if not query.strip():
        raise ValueError("Question cannot be empty")
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    results = vector_store.similarity_search_with_score(query, k=top_k)
    return [(doc, float(distance)) for doc, distance in results
            if max_distance is None or distance <= max_distance]


def search_articles(vector_store, query: str, top_k: int = TOP_K,
                    max_distance=MAX_COSINE_DISTANCE):
    return [doc for doc, _ in search_with_scores(
        vector_store, query, top_k, max_distance)]
