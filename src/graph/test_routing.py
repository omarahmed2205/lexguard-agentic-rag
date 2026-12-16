
from src.graph.routing import intent_router_node
from src.graph.state import GraphState


test_cases = [
    "What is the maximum probation period under Egyptian labor law?",
    "Please review this employment contract and identify risky clauses.",
    "Hello, how are you?",
    "Can you explain how to build a mobile game?"
]


for query in test_cases:

    initial_state: GraphState = {
        "user_query": query
    }

    result = intent_router_node(initial_state)

    print("\nUser Query:", query)
    print("Detected Intent:", result["intent"])
    print("Retrieval Query:", result["retrieval_query"])
