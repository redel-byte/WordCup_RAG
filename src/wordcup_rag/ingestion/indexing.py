from pathlib import Path
from typing import TYPE_CHECKING

from wordcup_rag.config.settings import CHROMA_DB, COLLECTION_NAME, PDF_PATH
from wordcup_rag.embeddings.embedding_model import create_embeddings
from wordcup_rag.ingestion.preprocessing import prepare_paragraphs
from wordcup_rag.ingestion.chunking import chunk_paragraphs
from wordcup_rag.retrieval.vector_store import create_vector_store

if TYPE_CHECKING:
    from langchain_chroma import Chroma
    from langchain_core.embeddings import Embeddings


def index_pdf(
    pdf_path: Path = PDF_PATH,
    persist_directory: Path = CHROMA_DB,
    collection_name: str = COLLECTION_NAME,
    embeddings: "Embeddings | None" = None,
) -> "Chroma":
    chunks = chunk_paragraphs(prepare_paragraphs(pdf_path))
    if embeddings is None:
        embeddings = create_embeddings()
    return create_vector_store(chunks, embeddings, persist_directory, collection_name)
