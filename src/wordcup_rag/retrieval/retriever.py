from typing import TYPE_CHECKING

from langchain_core.documents import Document

if TYPE_CHECKING:
    from langchain_chroma import Chroma


def search_articles(vector_store: "Chroma", query: str) -> list[Document]:
    if not query.strip():
        raise ValueError("Search query cannot be empty")
    return vector_store.similarity_search(query)
