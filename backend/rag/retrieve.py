
"""Search the telecom knowledge base using semantic similarity."""

from backend.rag.vector_store import get_vector_store


def search_knowledge_base(query: str, k: int = 3):
    """Retrieve the most relevant knowledge-base chunks."""

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(
        query,
        k=k,
    )

    print(f"\nQuestion: {query}")
    print("\nRetrieved knowledge:\n")

    for index, (document, score) in enumerate(results, start=1):
        print(f"--- Result {index} ---")
        print(f"Source: {document.metadata.get('source')}")
        print(f"Similarity distance: {score:.4f}")
        print(document.page_content)
        print()


if __name__ == "__main__":
    search_knowledge_base(
        "What could cause high latency and packet loss in a telecom network?"
    )
