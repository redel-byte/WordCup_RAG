from typing import TYPE_CHECKING

from langchain_core.documents import Document

if TYPE_CHECKING:
    from langchain_chroma import Chroma


def search_articles(vector_store: "Chroma", query: str,top_k=5) -> list[Document]:
    return vector_store.similarity_search(query,k=top_k)
