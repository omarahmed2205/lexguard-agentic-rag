
from langchain_huggingface import HuggingFaceEmbeddings

from src.ingestion.loader import load_law_documents


# ==========================================
# 1. Model Configuration
# ==========================================

MODEL_NAME = "BAAI/bge-m3"

embeddings = HuggingFaceEmbeddings(
    model_name=MODEL_NAME,
    model_kwargs={
        "device": "cpu"
    },
    encode_kwargs={
        "normalize_embeddings": True,
        "batch_size": 16
    }
)


# ==========================================
# 2. Load Sample Legal Document
# ==========================================

documents = load_law_documents()

# Select an actual legal article, not the preamble
sample_document = next(
    doc for doc in documents
    if doc.metadata["section"] == "main_law"
)

english_text = sample_document.page_content

arabic_query = "ما هي شروط فترة الاختبار في عقد العمل؟"


# ==========================================
# 3. Generate Embeddings
# ==========================================

print("\nGenerating English document embedding...")

english_vector = embeddings.embed_documents(
    [english_text]
)[0]

print("Generating Arabic query embedding...")

arabic_vector = embeddings.embed_query(arabic_query)


# ==========================================
# 4. Validate Embeddings
# ==========================================

print("\n" + "=" * 60)
print("BGE-M3 EMBEDDING TEST")
print("=" * 60)

print(f"Model: {MODEL_NAME}")
print(f"English vector dimensions: {len(english_vector)}")
print(f"Arabic vector dimensions: {len(arabic_vector)}")

print(
    "English vector normalized:",
    round(sum(x * x for x in english_vector) ** 0.5, 4)
)

print(
    "Arabic vector normalized:",
    round(sum(x * x for x in arabic_vector) ** 0.5, 4)
)

assert len(english_vector) == 1024
assert len(arabic_vector) == 1024

print("\nBGE-M3 TEST PASSED!")
