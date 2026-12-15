
from qdrant_client import models

from src.ingestion.vector_store import get_vector_store


TEST_CASES = [
    {
        "query": "What is the maximum probation period?",
        "source_type": "law",
        "expected_document": "law_main_law_90",
    },
    {
        "query": "What are the annual leave entitlements?",
        "source_type": "law",
        "expected_document": "law_main_law_124",
    },
    {
        "query": "Who determines annual leave dates?",
        "source_type": "law",
        "expected_document": "law_main_law_125",
    },
    {
        "query": "What details identify the employer and employee?",
        "source_type": "template",
        "expected_document": "template_1_parties",
    },
    {
        "query": "What are the working hours and weekly rest details?",
        "source_type": "template",
        "expected_document": "template_5_working_hours_and_weekly_rest",
    },
    {
        "query": "What does the contract say about termination?",
        "source_type": "template",
        "expected_document": "template_10_termination",
    },
]


def run_benchmark():

    print("\n" + "=" * 60)
    print("LEXGUARD AI - RETRIEVAL BENCHMARK")
    print("=" * 60)

    vector_store = get_vector_store()

    hits = 0
    reciprocal_ranks = []

    try:

        for case_number, case in enumerate(TEST_CASES, start=1):

            query = case["query"]
            source_type = case["source_type"]
            expected_id = case["expected_document"]

            search_filter = models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.source_type",
                        match=models.MatchValue(value=source_type),
                    )
                ]
            )

            results = vector_store.similarity_search(
                query=query,
                k=3,
                filter=search_filter,
            )

            found_rank = None

            print(f"\nTest {case_number}: {query}")
            print("-" * 60)

            for rank, doc in enumerate(results, start=1):

                article_id = doc.metadata.get("article_id")

                print(f"Rank {rank}: {article_id}")

                if article_id == expected_id:
                    found_rank = rank

            if found_rank is not None:

                hits += 1
                reciprocal_ranks.append(1 / found_rank)

                print(f"RESULT: PASS - Found at rank {found_rank}")

            else:

                reciprocal_ranks.append(0)
                print("RESULT: FAIL - Expected document not found")

    finally:
        vector_store.client.close()

    total = len(TEST_CASES)

    hit_at_3 = hits / total
    mrr = sum(reciprocal_ranks) / total

    print("\n" + "=" * 60)
    print("BENCHMARK SUMMARY")
    print("=" * 60)

    print(f"Total test cases: {total}")
    print(f"Successful retrievals: {hits}")
    print(f"Failed retrievals: {total - hits}")
    print(f"Hit@3: {hit_at_3:.2f}")
    print(f"MRR: {mrr:.2f}")

    print("=" * 60)


if __name__ == "__main__":
    run_benchmark()
