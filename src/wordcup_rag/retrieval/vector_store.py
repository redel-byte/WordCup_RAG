import hashlib
import json
from pathlib import Path
from typing import TYPE_CHECKING

from langchain_core.documents import Document
from wordcup_rag.config.settings import CHROMA_DB, COLLECTION_NAME
from wordcup_rag.embeddings.embedding_model import create_embeddings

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

    ids = [hashlib.sha256(json.dumps(
        [d.page_content, d.metadata], sort_keys=True, ensure_ascii=False,
    ).encode("utf-8")).hexdigest() for d in documents]

    store = Chroma(
        embedding_function=embeddings,
        collection_name=collection_name,
        persist_directory=str(persist_directory),
        collection_configuration={"hnsw": {"space": "cosine"}},
    )
    if store._collection.configuration["hnsw"]["space"] != "cosine":
        raise ValueError("Existing collection uses another distance. Choose a fresh collection name.")
    store.add_documents(documents=documents, ids=ids)
    active_ids = set(ids)
    for source in {d.metadata["source"] for d in documents}:
        old_ids = store.get(where={"source": source}, include=[])["ids"]
        stale_ids = [doc_id for doc_id in old_ids if doc_id not in active_ids]
        if stale_ids:
            store.delete(ids=stale_ids)
    return store

def load_chroma_db(persist_directory: Path = CHROMA_DB,
                   collection_name: str = COLLECTION_NAME, embeddings=None):
    """Open an existing collection; never create an empty one by accident."""
    if embeddings is None:
        embeddings = create_embeddings()
    store = Chroma(
        persist_directory=str(persist_directory),
        embedding_function=embeddings,
        collection_name=collection_name,
        create_collection_if_not_exists=False,
    )
    if store._collection.configuration["hnsw"]["space"] != "cosine":
        raise ValueError("Existing collection is not cosine. Index a fresh cosine collection.")
    return store
