
from src.ingestion.vector_store import get_vector_store
from qdrant_client import models


def test_retrieval():

    print("\n" + "=" * 60)
    print("LEXGUARD AI - RETRIEVAL TEST")
    print("=" * 60)

    # Load the vector store only once.
    vector_store = get_vector_store()

    test_cases = [
        {
            "query": "What are the conditions of probation?",
            "source_type": "law",
        },
        {
            "query": "ما هي شروط الإجازة السنوية للعامل؟",
            "source_type": "law",
        },
        {
            "query": (
                "What information should be included "
                "about the employee and employer?"
            ),
            "source_type": "template",
        },
        {
            "query": (
                "What does the contract say about "
                "working hours and weekly rest?"
            ),
            "source_type": "template",
        },
    ]

    try:

        for case in test_cases:

            query = case["query"]
            source_type = case["source_type"]

            print("\n" + "=" * 60)
            print(f"Query: {query}")
            print(f"Filter: {source_type}")
            print("=" * 60)

            # Filter results using metadata.
            search_filter = models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.source_type",
                        match=models.MatchValue(
                            value=source_type
                        )
                    )
                ]
            )

            results = vector_store.similarity_search(
                query=query,
                k=3,
                filter=search_filter,
            )

            if not results:
                print("No results found.")
                continue

            for index, doc in enumerate(results, start=1):

                metadata = doc.metadata

                print(f"\nResult {index}")
                print("-" * 40)

                print(
                    "Source type:",
                    metadata.get("source_type")
                )

                print(
                    "Article ID:",
                    metadata.get("article_id")
                )

                print(
                    "Title:",
                    metadata.get("article_title")
                )

                print(
                    "Page:",
                    metadata.get("page_start")
                )

                print(
                    "Chunk index:",
                    metadata.get("chunk_index")
                )

                print("\nContent:")
                print(doc.page_content[:500])

    finally:
        # Release the local Qdrant storage lock.
        vector_store.client.close()


if __name__ == "__main__":
    test_retrieval()
