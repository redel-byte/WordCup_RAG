from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from transformers import AutoTokenizer

from wordcup_rag.config.settings import (
    CHUNK_MAX_TOKENS,
    CHUNK_OVERLAP_TOKENS,
    EMBEDDING_MODEL_NAME,
)


def chunk_paragraphs(documents: list[Document]) -> list[Document]:
    tokenizer = AutoTokenizer.from_pretrained(EMBEDDING_MODEL_NAME)
    chunks = []

    for doc in documents:
        title = doc.metadata.get("article_title", "")
        prefix = f"{title}\n" if title else ""
        body_limit = CHUNK_MAX_TOKENS - len(tokenizer.encode(prefix)) - 2

        if body_limit <= CHUNK_OVERLAP_TOKENS:
            raise ValueError("Article title is too long for this chunk size")

        splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
            tokenizer,
            chunk_size=body_limit,
            chunk_overlap=CHUNK_OVERLAP_TOKENS,
        )

        for index, part in enumerate(splitter.split_documents([doc])):
            part.page_content = prefix + part.page_content
            part.metadata["chunk_index"] = index
            chunks.append(part)

    return chunks