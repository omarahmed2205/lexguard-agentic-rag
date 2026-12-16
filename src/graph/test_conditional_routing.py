
from src.graph.routing import (
    intent_router_node,
    route_by_intent
)

test_cases = [
    ("What is the probation period?", "legal_qa"),
    ("Review my employment contract.", "contract_audit"),
    ("Hello!", "general"),
    ("Explain how to build a mobile game.", "out_of_scope")
]

for query, expected_intent in test_cases:

    state = {"user_query": query}

    # Step 1: Detect intent
    update = intent_router_node(state)
    state.update(update)

    # Step 2: Determine destination
    destination = route_by_intent(state)

    print("\nQuery:", query)
    print("Intent:", state["intent"])
    print("Destination:", destination)

    assert destination == expected_intent

print("\nAll conditional routing tests passed!")
