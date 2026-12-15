from pathlib import Path

from qdrant_client import QdrantClient, models
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore

from src.ingestion.loader import load_all_documents


# ==========================================
# 1. Configuration
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

VECTOR_DB_PATH = PROJECT_ROOT / "data" / "vector_db"

COLLECTION_NAME = "lexguard_labor_law"

MODEL_NAME = "BAAI/bge-m3"

BATCH_SIZE = 4

DEFAULT_TOP_K = 4


# ==========================================
# 2. Embedding Model
# ==========================================

def get_embeddings():

    print("\nLoading BGE-M3 embedding model...")

    embeddings = HuggingFaceEmbeddings(
        model_name=MODEL_NAME,
        model_kwargs={
            "device": "cpu"
        },
        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": BATCH_SIZE
        }
    )

    print("Embedding model loaded successfully.")

    return embeddings


# ==========================================
# 3. Remove Existing Project Collection
# ==========================================

def reset_project_collection():

    VECTOR_DB_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    client = QdrantClient(
        path=str(VECTOR_DB_PATH)
    )

    try:

        if client.collection_exists(
            collection_name=COLLECTION_NAME
        ):

            print(
                f"Deleting existing collection: {COLLECTION_NAME}"
            )

            client.delete_collection(
                collection_name=COLLECTION_NAME
            )

            print("Existing project collection deleted.")

    finally:
        client.close()


# ==========================================
# 4. Build Vector Store
# ==========================================

def build_vector_store():

    print("\n" + "=" * 60)
    print("LEXGUARD AI - VECTOR INDEXING")
    print("=" * 60)

    # Load law and template chunks.
    documents = load_all_documents()

    if not documents:
        raise ValueError(
            "No documents were loaded. Cannot build vector store."
        )

    # Reset only our project's collection.
    # Other collections in the local Qdrant database remain untouched.
    reset_project_collection()

    embeddings = get_embeddings()

    print("\nIndexing documents into Qdrant...")

    vector_store = QdrantVectorStore.from_documents(
        documents=documents,
        embedding=embeddings,
        path=str(VECTOR_DB_PATH),
        collection_name=COLLECTION_NAME,
        batch_size=BATCH_SIZE,
    )

    source_counts = {}

    for doc in documents:

        source_type = doc.metadata["source_type"]

        source_counts[source_type] = (
            source_counts.get(source_type, 0) + 1
        )

    print("\n" + "=" * 60)
    print("VECTOR INDEXING COMPLETED SUCCESSFULLY")
    print("=" * 60)

    print(f"Collection: {COLLECTION_NAME}")
    print(f"Total chunks indexed: {len(documents)}")
    print(f"Chunks by source: {source_counts}")
    print(f"Vector database: {VECTOR_DB_PATH}")

    print("=" * 60)

    return vector_store


# ==========================================
# 5. Load Existing Vector Store
# ==========================================

def get_vector_store():

    if not VECTOR_DB_PATH.exists():

        raise FileNotFoundError(
            "Vector database does not exist. "
            "Run build_vector_store() first."
        )

    client = QdrantClient(
        path=str(VECTOR_DB_PATH)
    )

    try:

        collection_exists = client.collection_exists(
            collection_name=COLLECTION_NAME
        )

    finally:
        client.close()

    if not collection_exists:

        raise ValueError(
            f"Collection '{COLLECTION_NAME}' does not exist. "
            "Run build_vector_store() first."
        )

    embeddings = get_embeddings()

    vector_store = QdrantVectorStore.from_existing_collection(
        embedding=embeddings,
        path=str(VECTOR_DB_PATH),
        collection_name=COLLECTION_NAME,
    )

    return vector_store


# ==========================================
# 6. Reusable Retriever
# ==========================================

def get_retriever(
    k: int = DEFAULT_TOP_K,
    source_type: str | None = None
):

    if k < 1:
        raise ValueError("k must be at least 1.")

    vector_store = get_vector_store()

    search_kwargs = {
        "k": k
    }

    # Optional metadata filtering.
    if source_type is not None:

        if source_type not in ["law", "template"]:
            raise ValueError(
                "source_type must be 'law', 'template', or None."
            )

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

        search_kwargs["filter"] = search_filter

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs=search_kwargs
    )


# ==========================================
# 7. Run Indexing
# ==========================================

if __name__ == "__main__":

    build_vector_store()