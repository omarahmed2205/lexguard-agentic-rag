
import json

from src.graph.llm import get_router_llm
from src.graph.prompts import INTENT_ROUTER_PROMPT


# Initialize Router LLM
llm = get_router_llm()

# Connect Prompt with LLM
router_chain = INTENT_ROUTER_PROMPT | llm


# Test Cases
test_cases = [
    "What is the maximum probation period under Egyptian labor law?",
    "Please review this employment contract and identify risky clauses.",
    "Hello, how are you?",
    "Can you explain how to build a mobile game?"
]


# Run Tests
for query in test_cases:

    response = router_chain.invoke({
        "user_query": query
    })

    try:
        result = json.loads(response.content)

        print("\nUser Query:", query)
        print("Intent:", result["intent"])
        print("Retrieval Query:", result["retrieval_query"])

    except (json.JSONDecodeError, KeyError):
        print("\nInvalid Router Output:")
        print(response.content)
