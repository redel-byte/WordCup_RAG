from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def load_pdf_pages(pdf_path: Path) -> list[Document]:
    return PyPDFLoader(str(pdf_path), mode="page").load()
