
from qdrant_client import QdrantClient, models

# 1. Start Qdrant in local persistent mode
client = QdrantClient(path="data/vector_db")

collection_name = "lexguard_test"

# 2. Create collection if it doesn't exist
if not client.collection_exists(collection_name):
    client.create_collection(
        collection_name=collection_name,
        vectors_config=models.VectorParams(
            size=3,
            distance=models.Distance.COSINE
        )
    )

# 3. Insert a sample vector
client.upsert(
    collection_name=collection_name,
    points=[
        models.PointStruct(
            id=1,
            vector=[0.1, 0.2, 0.3],
            payload={
                "law": "Egyptian Labor Law",
                "article": "Article 69",
                "content": "Sample legal provision"
            }
        )
    ]
)

# 4. Search for a similar vector
results = client.query_points(
    collection_name=collection_name,
    query=[0.1, 0.2, 0.3],
    limit=1
)

# 5. Display results
for point in results.points:
    print("Retrieved Document:", point.payload)
    print("Similarity Score:", point.score)

client.close()
