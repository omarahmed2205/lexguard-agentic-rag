from unittest.mock import Mock, patch

from src.graph import query_rewriter


# Test 1: Evaluation succeeds.
state = {
    "evaluation_feedback": "PASS",
    "retry_count": 0,
    "max_retries": 3
}

assert query_rewriter.route_after_evaluation(state) == "review"

print("TEST 1: First-pass success - PASSED")


# Test 2: Evaluation fails with retries available.
state = {
    "evaluation_feedback": "FAIL: Missing legal evidence.",
    "retry_count": 0,
    "max_retries": 3
}

assert query_rewriter.route_after_evaluation(state) == "rewrite"

print("TEST 2: Failed evaluation routing - PASSED")


# Test 3: Rewrite query and increment retry counter.
mock_llm = Mock()

mock_llm.invoke.return_value.content = (
    "Employment contract termination statutory notice requirements"
)

with patch.object(
    query_rewriter,
    "get_analysis_llm",
    return_value=mock_llm
):

    update = query_rewriter.query_rewriter_node(state)

assert update["retry_count"] == 1

assert update["retrieval_query"]

print("TEST 3: Query rewriting - PASSED")
print("New query:", update["retrieval_query"])


# Test 4: Maximum retries reached.
state = {
    "evaluation_feedback": "FAIL: Insufficient evidence.",
    "retry_count": 3,
    "max_retries": 3
}

assert (
    query_rewriter.route_after_evaluation(state)
    == "insufficient_evidence"
)

print("TEST 4: Maximum retries - PASSED")


# Test 5: Simulate the complete retry loop.
state = {
    "evaluation_feedback": "FAIL: Missing evidence.",
    "retry_count": 0,
    "max_retries": 3
}

with patch.object(
    query_rewriter,
    "get_analysis_llm",
    return_value=mock_llm
):

    while query_rewriter.route_after_evaluation(state) == "rewrite":

        state.update(
            query_rewriter.query_rewriter_node(state)
        )

        print("Retry:", state["retry_count"])

assert state["retry_count"] == 3

assert (
    query_rewriter.route_after_evaluation(state)
    == "insufficient_evidence"
)

print("TEST 5: Retry loop simulation - PASSED")

print("\nALL SELF-CORRECTION TESTS PASSED!")