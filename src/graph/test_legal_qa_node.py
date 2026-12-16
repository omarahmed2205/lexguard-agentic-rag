from src.graph.routing import (
    legal_qa_node,
    get_law_retriever
)

retriever = get_law_retriever()

try:
    test_state = {
         "user_query": "What are the legal requirements for establishing a private university in Egypt?"
    }

    print("\nLEXGUARD AI - LEGAL Q&A TEST")
    print("=" * 60)

    result = legal_qa_node(test_state)

    print("\nRetrieved Documents:")
    print(len(result["retrieved_docs"]))

    print("\nGenerated Answer:")
    print(result["answer"])

    print("\nLEGAL Q&A TEST COMPLETED")

finally:
    retriever.vectorstore.client.close()
    get_law_retriever.cache_clear()