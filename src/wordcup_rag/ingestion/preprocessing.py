import re
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document


def clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def prepare_pdf(pdf_path: Path) -> list[Document]:
    pages = PyPDFLoader(str(pdf_path), mode="page").load()

    prepared = []
    for physical_page, raw in enumerate(pages, start=1):
        if not 8 <= physical_page <= 72:
            continue

        cleaned = clean_text(raw.page_content)
        if not cleaned:
            raise ValueError(f"No extracted text on physical page {physical_page}")

        prepared.append(
            Document(
                page_content=cleaned,
                metadata={
                    "source": pdf_path.name,
                    "physical_page": physical_page,
                    "pdf_page_index": physical_page - 1,
                    "pdf_page_label": raw.metadata.get("page_label"),
                },
            )
        )

    return prepared

def remove_page_furniture(text: str, physical_page: int) -> str:
    lines = text.splitlines()

    if 2 <= len(lines) <= 5 and re.fullmatch(r"[IVXLCDM]+[ \t]*\.", lines[0]):
        return ""

    for index, line in enumerate(lines[:4]):
        if line == str(physical_page):
            return "\n".join(lines[index + 1:]).strip()

    return text


def prepare_articles(pdf_path: Path) -> list[Document]:
    pages = PyPDFLoader(str(pdf_path), mode="page").load()

    prepared = []
    for physical_page, raw in enumerate(pages, start=1):
        if not 8 <= physical_page <= 72:
            continue

        cleaned = clean_text(raw.page_content)
        if not cleaned:
            raise ValueError(f"No extracted text on physical page {physical_page}")

        cleaned = remove_page_furniture(cleaned, physical_page)
        if not cleaned:
            continue

        prepared.append(
            Document(
                page_content=cleaned,
                metadata={
                    "source": pdf_path.name,
                    "physical_page": physical_page,
                    "pdf_page_index": physical_page - 1,
                    "pdf_page_label": raw.metadata.get("page_label"),
                },
            )
        )
    full_text = "\n".join(page.page_content for page in prepared)
    headings = list(
        re.finditer(r"^ARTICLE[ \t]+(\d+):", full_text, re.MULTILINE)
    )

    articles = []
    for index, heading in enumerate(headings):
        end = (
            headings[index + 1].start()
            if index + 1 < len(headings)
            else len(full_text)
        )
        articles.append(
            Document(
                page_content=full_text[heading.start():end].strip(),
                metadata={
                    "source": pdf_path.name,
                    "article_number": int(heading.group(1)),
                },
            )
        )

    return articles
