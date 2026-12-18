from src.graph.redliner import contract_redliner_node


# Synthetic contract for testing.
original_contract = """
## Salary
Monthly salary is 10000 EGP.

## Termination
Original termination clause.
"""


finding = {
    "clause_id": "C-002",
    "risk_level": "high",
    "text": "Original termination clause.",
    "proposed_revision": "Approved revised termination clause."
}


state = {
    "contract_text": original_contract,
    "evaluation_feedback": "PASS",
    "approval_status": "approved",
    "findings": [finding]
}


# Test 1: Approved revision.
result = contract_redliner_node(state)

assert (
    "Approved revised termination clause."
    in result["redlined_contract"]
)

assert (
    "Original termination clause."
    not in result["redlined_contract"]
)

assert (
    "Monthly salary is 10000 EGP."
    in result["redlined_contract"]
)

print("TEST 1: Approved Revision - PASSED")


# Test 2: Rejected revision.
result = contract_redliner_node({
    **state,
    "approval_status": "rejected"
})

assert result["redlined_contract"] == original_contract

print("TEST 2: Rejected Revision - PASSED")


# Test 3: No approval.
result = contract_redliner_node({
    **state,
    "approval_status": "pending"
})

assert result["redlined_contract"] == original_contract

print("TEST 3: Unauthorized Change Prevention - PASSED")


# Test 4: Failed evaluation.
result = contract_redliner_node({
    **state,
    "evaluation_feedback": "FAIL"
})

assert result["redlined_contract"] == original_contract

print("TEST 4: Unverified Revision Prevention - PASSED")


# Test 5: Ambiguous original text.
duplicate_contract = (
    original_contract
    + "\nOriginal termination clause."
)

result = contract_redliner_node({
    **state,
    "contract_text": duplicate_contract
})

assert result["redlined_contract"] == duplicate_contract

print("TEST 5: Ambiguous Replacement Prevention - PASSED")


print("\nALL REDLINER TESTS PASSED!")