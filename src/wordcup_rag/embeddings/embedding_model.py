from typing import TYPE_CHECKING

from wordcup_rag.config.settings import EMBEDDING_DEVICE, EMBEDDING_MODEL_NAME

if TYPE_CHECKING:
    from langchain_huggingface import HuggingFaceEmbeddings


def create_embeddings(
    model_name: str = EMBEDDING_MODEL_NAME,
    device: str = EMBEDDING_DEVICE,
) -> "HuggingFaceEmbeddings":
    from langchain_huggingface import HuggingFaceEmbeddings

    return HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": device},
        encode_kwargs={"normalize_embeddings": True},
    )
