from wordcup_rag.config.settings import EMBEDDING_DEVICE, EMBEDDING_MODEL_NAME
from langchain_huggingface import HuggingFaceEmbeddings


def create_embeddings(
    model_name: str = EMBEDDING_MODEL_NAME,
    device: str = EMBEDDING_DEVICE,
):

    return HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": device},
        encode_kwargs={"normalize_embeddings": True},
    )