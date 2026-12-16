from src.ingestion.vector_store import get_retriever

retriever = get_retriever(k=1, source_type="law")

query = "What is the maximum probation period?"

documents = retriever.invoke(query)

print("\nLEGAL RETRIEVAL TEST")
print("=" * 50)

print(f"Documents retrieved: {len(documents)}")

for index, doc in enumerate(documents, start=1):
    print(f"\nDocument {index}")
    print("-" * 50)

    print("Metadata:")
    for key, value in doc.metadata.items():
        print(f"{key}: {value}")

    print("\nContent:")
    print(doc.page_content[:500])