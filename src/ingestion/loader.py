from pathlib import Path
import re

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ==========================================
# 1. Project Configuration
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PDF_PATH = (
    PROJECT_ROOT
    / "data"
    / "knowledge_base"
    / "laws"
    / "Translation-of-Labor-law-No.-14-of-2025.pdf"
)

TEMPLATE_PATH = (
    PROJECT_ROOT
    / "data"
    / "knowledge_base"
    / "templates"
    / "employment_contract_template.md"
)


# ==========================================
# 2. Patterns
# ==========================================

ARTICLE_PATTERN = re.compile(
    r"(?im)^[ \t]*"
    r"(Article\s+(\d+[A-Za-z]?)"
    r"\s*(?:[–—-]\s*([^:\n]+?))?\s*:)"
)

PAGE_PATTERN = re.compile(r"\[\[PAGE:(\d+)\]\]")

# Detect Markdown headings such as:
# ## 1. Parties
# ## 2. Start Date and Contract Duration
HEADING_PATTERN = re.compile(
    r"(?m)^#{1,3}\s+(.+?)\s*$"
)


# ==========================================
# 3. PDF Text Extraction
# ==========================================

def extract_pdf_text(pdf_path: Path) -> tuple[str, int]:

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"Legal PDF not found: {pdf_path}"
        )

    reader = PdfReader(str(pdf_path))

    pages_text = []

    for page_number, page in enumerate(reader.pages, start=1):

        page_text = page.extract_text() or ""

        pages_text.append(
            f"\n[[PAGE:{page_number}]]\n{page_text}"
        )

    full_text = "\n".join(pages_text)

    return full_text, len(reader.pages)


# ==========================================
# 4. Article-Level Document Creation
# ==========================================

def create_article_documents(
    full_text: str,
    source_name: str
) -> list[Document]:

    matches = list(ARTICLE_PATTERN.finditer(full_text))

    if not matches:
        raise ValueError(
            "No article headings were detected in the legal PDF."
        )

    page_markers = [
        (match.start(), int(match.group(1)))
        for match in PAGE_PATTERN.finditer(full_text)
    ]

    def get_page_at(position):

        page = None

        for marker_position, page_number in page_markers:

            if marker_position > position:
                break

            page = page_number

        return page

    documents = []

    # --------------------------------------
    # Preamble
    # --------------------------------------

    preamble = full_text[:matches[0].start()]
    preamble = PAGE_PATTERN.sub("", preamble).strip()

    if preamble:

        documents.append(
            Document(
                page_content=preamble,
                metadata={
                    "source": source_name,
                    "source_type": "law",
                    "section": "preamble",
                    "article_number": "preamble",
                    "article_title": "Preamble",
                    "article_id": "law_preamble",
                    "page_start": 1,
                    "page_end": get_page_at(
                        matches[0].start()
                    ),
                }
            )
        )

    # --------------------------------------
    # Articles
    # --------------------------------------

    for index, match in enumerate(matches):

        start = match.start()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(full_text)
        )

        article_text = full_text[start:end]

        page_start = get_page_at(start)
        page_end = get_page_at(end - 1)

        article_text = PAGE_PATTERN.sub(
            "",
            article_text
        ).strip()

        article_number = match.group(2)

        article_title = (
            match.group(3) or ""
        ).strip()

        if "promulgation" in article_title.lower():
            section = "promulgation"
        else:
            section = "main_law"

        article_id = f"law_{section}_{article_number}"

        documents.append(
            Document(
                page_content=article_text,
                metadata={
                    "source": source_name,
                    "source_type": "law",
                    "section": section,
                    "article_number": article_number,
                    "article_title": article_title or "Untitled",
                    "article_id": article_id,
                    "page_start": page_start,
                    "page_end": page_end,
                }
            )
        )

    return documents


# ==========================================
# 5. Template Section-Level Document Creation
# ==========================================

def create_template_documents(
    template_path: Path
) -> list[Document]:

    if not template_path.exists():
        raise FileNotFoundError(
            f"Employment contract template not found: {template_path}"
        )

    template_text = template_path.read_text(
        encoding="utf-8"
    )

    matches = list(
        HEADING_PATTERN.finditer(template_text)
    )

    if not matches:
        raise ValueError(
            "No Markdown section headings were detected in the template."
        )

    documents = []

    for index, match in enumerate(matches):

        start = match.start()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(template_text)
        )

        section_text = template_text[start:end].strip()

        section_title = match.group(1).strip()

        # Create a stable ID from the section title.
        section_slug = re.sub(
            r"[^a-z0-9]+",
            "_",
            section_title.lower()
        ).strip("_")

        section_id = f"template_{section_slug}"

        documents.append(
            Document(
                page_content=section_text,
                metadata={
                    "source": template_path.name,
                    "source_type": "template",
                    "section": "contract_template",
                    "article_number": None,
                    "article_title": section_title,
                    "article_id": section_id,
                }
            )
        )

    return documents


# ==========================================
# 6. Chunking
# ==========================================

def split_documents(
    source_documents: list[Document]
) -> list[Document]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=150,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    chunks = splitter.split_documents(source_documents)

    # Add chunk index inside each source document.
    counters = {}

    for chunk in chunks:

        document_id = chunk.metadata["article_id"]

        chunk_index = counters.get(document_id, 0)

        chunk.metadata["chunk_index"] = chunk_index

        counters[document_id] = chunk_index + 1

    return chunks


# ==========================================
# 7. Document Validation
# ==========================================

def validate_documents(
    source_documents: list[Document],
    chunks: list[Document]
):

    document_ids = [
        doc.metadata["article_id"]
        for doc in source_documents
    ]

    duplicate_ids = {
        document_id
        for document_id in document_ids
        if document_ids.count(document_id) > 1
    }

    missing_law_pages = [
        doc.metadata["article_id"]
        for doc in source_documents
        if (
            doc.metadata["source_type"] == "law"
            and doc.metadata.get("page_start") is None
        )
    ]

    source_distribution = {}
    section_distribution = {}

    for doc in source_documents:

        source_type = doc.metadata["source_type"]
        section = doc.metadata["section"]

        source_distribution[source_type] = (
            source_distribution.get(source_type, 0) + 1
        )

        section_distribution[section] = (
            section_distribution.get(section, 0) + 1
        )

    print("\n" + "=" * 60)
    print("DOCUMENT VALIDATION")
    print("=" * 60)

    print("Source distribution:", source_distribution)
    print("Section distribution:", section_distribution)
    print("Duplicate document IDs:", duplicate_ids)
    print("Law documents missing page numbers:", len(missing_law_pages))
    print("Total source documents:", len(source_documents))
    print("Total chunks:", len(chunks))

    if duplicate_ids:
        print("\nWARNING: Duplicate document IDs detected!")

    if missing_law_pages:
        print("\nWARNING: Some law documents have no page metadata!")

    print("=" * 60)


# ==========================================
# 8. Complete Loading Pipeline
# ==========================================

def load_all_documents() -> list[Document]:

    # Load the law PDF.
    full_text, total_pages = extract_pdf_text(PDF_PATH)

    law_documents = create_article_documents(
        full_text=full_text,
        source_name=PDF_PATH.name
    )

    # Load the employment contract template.
    template_documents = create_template_documents(
        TEMPLATE_PATH
    )

    # Combine both sources before chunking.
    source_documents = (
        law_documents + template_documents
    )

    chunks = split_documents(source_documents)

    validate_documents(
        source_documents=source_documents,
        chunks=chunks
    )

    print("\n" + "=" * 60)
    print("LEXGUARD AI - INGESTION SUMMARY")
    print("=" * 60)

    print(f"PDF pages: {total_pages}")
    print(f"Law documents: {len(law_documents)}")
    print(f"Template sections: {len(template_documents)}")
    print(f"Total source documents: {len(source_documents)}")
    print(f"Total chunks: {len(chunks)}")

    print("\nFIRST 5 CHUNKS")
    print("-" * 60)

    for chunk in chunks[:5]:

        print("\nMetadata:")
        print(chunk.metadata)

        print("\nContent preview:")
        print(chunk.page_content[:300])

        print("-" * 60)

    return chunks


# Keep the old function name working for existing imports.
def load_law_documents() -> list[Document]:
    """
    Backward-compatible function name.

    It now loads both the law and the employment contract template.
    """
    return load_all_documents()


# ==========================================
# 9. Run Test
# ==========================================

if __name__ == "__main__":

    documents = load_all_documents()

    print("\nINGESTION TEST COMPLETED.")