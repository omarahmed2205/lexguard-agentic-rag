from src.graph.conversation_nodes import (
    general_node,
    out_of_scope_node
)


# Test 1: English greeting.
result = general_node({
    "user_query": "Hello"
})

assert "Welcome to LexGuard AI" in result["answer"]

print("TEST 1: English Greeting - PASSED")
print(result["answer"])


# Test 2: Arabic greeting.
result = general_node({
    "user_query": "السلام عليكم"
})

assert "أهلاً بك" in result["answer"]

print("\nTEST 2: Arabic Greeting - PASSED")
print(result["answer"])


# Test 3: English out-of-scope request.
result = out_of_scope_node({
    "user_query": "Who won the football match?"
})

assert "outside the scope" in result["answer"]

print("\nTEST 3: English Out of Scope - PASSED")
print(result["answer"])


# Test 4: Arabic out-of-scope request.
result = out_of_scope_node({
    "user_query": "مين كسب ماتش الكورة؟"
})

assert "خارج نطاق" in result["answer"]

print("\nTEST 4: Arabic Out of Scope - PASSED")
print(result["answer"])


print("\nALL CONVERSATION TESTS PASSED!")