
"""Load and split telecom knowledge-base documents."""

from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


PROJECT_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_BASE_DIR = PROJECT_ROOT / "knowledge_base"


def load_documents() -> list[Document]:
    """Load Markdown documents from the knowledge base."""

    documents = []

    markdown_files = sorted(
        KNOWLEDGE_BASE_DIR.rglob("*.md")
    )

    if not markdown_files:
        raise FileNotFoundError(
            f"No Markdown files found in {KNOWLEDGE_BASE_DIR}"
        )

    for file_path in markdown_files:
        content = file_path.read_text(encoding="utf-8").strip()

        if not content:
            print(f"Skipping empty file: {file_path.name}")
            continue

        document = Document(
            page_content=content,
            metadata={
                "source": str(
                    file_path.relative_to(PROJECT_ROOT)
                )
            },
        )

        documents.append(document)

    if not documents:
        raise ValueError(
            "All knowledge-base documents are empty."
        )

    return documents


def split_documents(
    documents: list[Document],
) -> list[Document]:
    """Split documents into smaller text chunks."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=100,
        add_start_index=True,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    return chunks


def run_ingestion():
    """Load documents and split them into chunks."""

    documents = load_documents()
    chunks = split_documents(documents)

    print("\nDocument ingestion completed!")
    print(f"Documents loaded: {len(documents)}")
    print(f"Total chunks created: {len(chunks)}")

    print("\nChunk details:")

    for index, chunk in enumerate(chunks, start=1):
        print(f"\nChunk {index}")
        print(f"Source: {chunk.metadata['source']}")
        print(f"Characters: {len(chunk.page_content)}")
        print(f"Content preview: {chunk.page_content[:150]}...")


if __name__ == "__main__":
    run_ingestion()
