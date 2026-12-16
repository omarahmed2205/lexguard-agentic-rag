
from src.graph.state import GraphState


def test_graph_state():

    state: GraphState = {
        "user_query": "What is the probation period?",
        "intent": "legal_qa",
        "retrieval_query": "probation period",
        "retry_count": 0,
        "max_retries": 3,
        "answer": "",
    }

    print("=" * 50)
    print("LEXGUARD AI - GRAPH STATE TEST")
    print("=" * 50)

    for key, value in state.items():
        print(f"{key}: {value}")

    print("\nGraphState initialized successfully!")


if __name__ == "__main__":
    test_graph_state()
