import re
from pathlib import Path
from bisect import bisect_right

from wordcup_rag.config.settings import FIRST_ARTICLE_PAGE, LAST_ARTICLE_PAGE
from wordcup_rag.ingestion.document_loader import load_pdf_pages
from langchain_core.documents import Document

def clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def split_article_into_paragraphs(text: str):
    parts = re.split(
        r"(?m)(?=^[ \t]*\d+\.\d+[ \t]+)",
        text
    )

    title = parts[0].strip()
    paragraphs = [part.strip() for part in parts[1:] if part.strip()]
    return title, paragraphs

def prepare_pdf(pdf_path: Path) -> list[Document]:
    pdf_path = Path(pdf_path)
    pages = load_pdf_pages(pdf_path)

    prepared = []
    for physical_page, raw in enumerate(pages, start=1):
        if not FIRST_ARTICLE_PAGE <= physical_page <= LAST_ARTICLE_PAGE:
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

def prepare_paragraphs(pdf_path: Path) -> list[Document]:
    pdf_path = Path(pdf_path)

    pages = []
    for page in prepare_pdf(pdf_path):
        page_number = page.metadata["physical_page"]
        cleaned = remove_page_furniture(page.page_content, page_number)

        if cleaned:
            pages.append((cleaned, page_number))

    if not pages:
        raise ValueError(f"No text found in {pdf_path}")

    page_starts = []
    page_numbers = []
    offset = 0

    for page_text, page_number in pages:
        page_starts.append(offset)
        page_numbers.append(page_number)
        offset += len(page_text) + 1  

    full_text = "\n".join(text for text, _ in pages)

    def page_at(position: int) -> int:
        index = bisect_right(page_starts, position) - 1
        return page_numbers[index]

    headings = list(
        re.finditer(r"(?m)^ARTICLE[ \t]+(\d+):", full_text)
    )

    if not headings:
        raise ValueError(f"No article headings found in {pdf_path}")

    paragraphs = []

    for article_index, heading in enumerate(headings):
        article_start = heading.start()
        article_end = (
            headings[article_index + 1].start()
            if article_index + 1 < len(headings)
            else len(full_text)
        )

        article_text = full_text[article_start:article_end]
        article_number = int(heading.group(1))

        matches = list(
            re.finditer(
                rf"(?m)^[ \t]*({article_number}\.\d+)[ \t]+",
                article_text,
            )
        )

        title_lines = []
        for line in article_text.splitlines():
            if line.strip() and line == line.upper():
                title_lines.append(line)
            else:
                break
        article_title = "\n".join(title_lines).strip()
        body_start = len(article_title)

        if not matches:
            body = article_text[body_start:].strip()
            if body:
                paragraphs.append(Document(
                    page_content=body,
                    metadata={
                        "source": pdf_path.name,
                        "article_number": article_number,
                        "article_title": article_title,
                        "paragraph_number": "unnumbered",
                        "page": page_at(article_start),
                        "page_end": page_at(article_start + len(article_text.rstrip()) - 1),
                    },
                ))
            continue

        preamble = article_text[body_start:matches[0].start()].strip()
        if preamble:
            paragraphs.append(Document(
                page_content=preamble,
                metadata={
                    "source": pdf_path.name,
                    "article_number": article_number,
                    "article_title": article_title,
                    "paragraph_number": "preamble",
                    "page": page_at(article_start + body_start),
                    "page_end": page_at(article_start + matches[0].start() - 1),
                },
            ))

        for index, match in enumerate(matches):
            start = match.start()
            end = (
                matches[index + 1].start()
                if index + 1 < len(matches)
                else len(article_text)
            )

            raw_paragraph = article_text[start:end]
            paragraph_text = raw_paragraph.strip()

            first_position = article_start + start
            last_position = first_position + len(raw_paragraph.rstrip()) - 1

            paragraphs.append(
                Document(
                    page_content=paragraph_text,
                    metadata={
                        "source": pdf_path.name,
                        "article_number": article_number,
                        "article_title": article_title,
                        "paragraph_number": match.group(1),
                        "page": page_at(first_position),
                        "page_end": page_at(last_position),
                    },
                )
            )

    return paragraphs