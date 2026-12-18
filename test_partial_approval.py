from unittest.mock import patch

from src.graph.human_review import human_review_node
from src.graph.redliner import contract_redliner_node


state = {
    "contract_text": (
        "Original clause one.\n\n"
        "Original clause two.\n\n"
        "Original clause three."
    ),
    "evaluation_feedback": "PASS",
    "findings": [
        {
            "clause_id": f"C-00{i}",
            "text": f"Original clause {word}.",
            "risk_level": "high",
            "reason": "Synthetic test risk.",
            "sources": [],
            "proposed_revision": f"Revised clause {word}."
        }
        for i, word in enumerate(
            ["one", "two", "three"], start=1
        )
    ]
}


def run_decision(decision):

    with patch(
        "src.graph.human_review.interrupt",
        return_value=decision
    ):
        review = human_review_node(state)

    result = contract_redliner_node({
        **state,
        **review
    })

    return review, result


# TEST 1: Partial approval

review, result = run_decision({
    "approved_clause_ids": ["C-001", "C-003"]
})

assert review["approval_status"] == "approved"

assert result["redlined_contract"] == (
    "Revised clause one.\n\n"
    "Original clause two.\n\n"
    "Revised clause three."
)

print("TEST 1: Partial Approval - PASSED")


# TEST 2: Reject all

review, result = run_decision({
    "approved_clause_ids": []
})

assert review["approval_status"] == "rejected"

assert result["redlined_contract"] == (
    state["contract_text"]
)

print("TEST 2: Reject All - PASSED")


# TEST 3: Invalid clause ID

review, result = run_decision({
    "approved_clause_ids": ["C-999"]
})

assert review["approval_status"] == "invalid_decision"

assert result["redlined_contract"] == (
    state["contract_text"]
)

print("TEST 3: Invalid Clause ID - PASSED")


# TEST 4: Duplicate clause ID

review, result = run_decision({
    "approved_clause_ids": ["C-001", "C-001"]
})

assert review["approval_status"] == "invalid_decision"

assert result["redlined_contract"] == (
    state["contract_text"]
)

print("TEST 4: Duplicate Clause ID - PASSED")


# TEST 5: Legacy approval

review, result = run_decision("approve")

assert review["approval_status"] == "approved"

assert result["redlined_contract"] == (
    "Revised clause one.\n\n"
    "Revised clause two.\n\n"
    "Revised clause three."
)

print("TEST 5: Legacy Approval - PASSED")


# TEST 6: Invalid approval sent to redliner

result = contract_redliner_node({
    **state,
    "approval_status": "approved",
    "approved_clause_ids": ["C-999"]
})

assert result["redlined_contract"] == state["contract_text"]

print("TEST 6: Redliner Protection - PASSED")

print("\nALL PARTIAL APPROVAL TESTS PASSED!")