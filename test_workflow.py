from unittest.mock import patch
from langgraph.types import Command

from src.graph import workflow


contract = """
## Termination

Original termination clause.
"""


# Synthetic finding for workflow testing.
def mock_analyzer(state):

    return {
        "findings": [{
            **state["clauses"][0],
            "risk_level": "high",
            "reason": "Synthetic test risk.",
            "sources": [],
            "proposed_revision": "Revised termination clause."
        }]
    }


def mock_evaluator(state):

    return {
        "evaluation_feedback": "PASS"
    }


def mock_failed_evaluator(state):

    return {
        "evaluation_feedback": "FAIL: Missing evidence."
    }


def mock_rewriter(state):

    return {
        "retrieval_query": "Improved legal query",
        "retry_count": state["retry_count"] + 1
    }


# ==========================================
# Test 1: Complete audit with approval
# ==========================================

with patch.object(
    workflow,
    "risk_analyzer_node",
    mock_analyzer
), patch.object(
    workflow,
    "evaluator_node",
    mock_evaluator
):

    app = workflow.build_workflow()

    config = {
        "configurable": {
            "thread_id": "audit-approved"
        }
    }

    result = app.invoke({
        "contract_text": contract
    }, config=config)

    assert result.get("__interrupt__")

    result = app.invoke(
        Command(resume="approve"),
        config=config
    )

    assert result["approval_status"] == "approved"

    assert (
        "Revised termination clause."
        in result["redlined_contract"]
    )

    print("TEST 1: Complete Audit Approval - PASSED")


# ==========================================
# Test 2: Complete audit with rejection
# ==========================================

with patch.object(
    workflow,
    "risk_analyzer_node",
    mock_analyzer
), patch.object(
    workflow,
    "evaluator_node",
    mock_evaluator
):

    app = workflow.build_workflow()

    config = {
        "configurable": {
            "thread_id": "audit-rejected"
        }
    }

    result = app.invoke({
        "contract_text": contract
    }, config=config)

    assert result.get("__interrupt__")

    result = app.invoke(
        Command(resume="reject"),
        config=config
    )

    assert result["approval_status"] == "rejected"

    assert result["redlined_contract"] == contract

    print("TEST 2: Complete Audit Rejection - PASSED")


# ==========================================
# Test 3: Maximum retries
# ==========================================

with patch.object(
    workflow,
    "risk_analyzer_node",
    mock_analyzer
), patch.object(
    workflow,
    "evaluator_node",
    mock_failed_evaluator
), patch.object(
    workflow,
    "query_rewriter_node",
    mock_rewriter
):

    app = workflow.build_workflow()

    config = {
        "configurable": {
            "thread_id": "retry-limit"
        }
    }

    result = app.invoke({
        "contract_text": contract
    }, config=config)

    assert result["retry_count"] == 3

    assert result["approval_status"] == "blocked"

    assert result["redlined_contract"] == contract

    print("TEST 3: Complete Self-Correction Loop - PASSED")


print("\nALL WORKFLOW TESTS PASSED!")