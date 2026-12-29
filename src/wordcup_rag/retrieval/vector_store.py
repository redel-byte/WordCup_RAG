from pathlib import Path
from typing import TYPE_CHECKING

from langchain_core.documents import Document
from wordcup_rag.config.settings import CHROMA_DB, COLLECTION_NAME

if TYPE_CHECKING:
    from langchain_chroma import Chroma
    from langchain_core.embeddings import Embeddings


def create_vector_store(
    documents: list[Document],
    embeddings: "Embeddings",
    persist_directory: Path = CHROMA_DB,
    collection_name: str = COLLECTION_NAME,
) -> "Chroma":
    from langchain_chroma import Chroma

    if not documents:
        raise ValueError("Cannot index an empty document list")
    return Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=collection_name,
        persist_directory=str(persist_directory),
    )
