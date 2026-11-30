
"""Create and load the telecom knowledge-base vector store."""

from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from backend.rag.ingest import load_documents, split_documents

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DIR = PROJECT_ROOT / "artifacts" / "chroma_db"
COLLECTION_NAME = "telecom_knowledge"
EMBEDDING_MODEL = "gemini-embedding-2"


def get_embeddings():
    """Initialize Google embeddings through Vertex AI."""

    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        vertexai=True,
        project=None,
        location=None,
        output_dimensionality=768,
        task_type="RETRIEVAL_DOCUMENT",
    )


def build_vector_store():
    """Build the vector database from knowledge-base documents."""

    documents = load_documents()
    chunks = split_documents(documents)

    embeddings = get_embeddings()

    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
    )

    print("\nVector database created successfully!")
    print(f"Documents loaded: {len(documents)}")
    print(f"Chunks embedded: {len(chunks)}")
    print(f"Database location: {CHROMA_DIR}")

    return vector_store



def get_vector_store():
    """Load the existing database or build it if missing."""

    if not CHROMA_DIR.exists():
        print("Vector database not found. Building it now...")
        return build_vector_store()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
    )

    if vector_store._collection.count() == 0:
        print("Vector database is empty. Building it now...")
        return build_vector_store()

    print("Existing ChromaDB database loaded successfully.")

    return vector_store


if __name__ == "__main__":
    build_vector_store()
