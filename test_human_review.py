from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from src.graph.state import GraphState
from src.graph.human_review import human_review_node


# ==========================================
# Build temporary test workflow
# ==========================================

builder = StateGraph(GraphState)

builder.add_node("human_review", human_review_node)

builder.add_edge(START, "human_review")
builder.add_edge("human_review", END)

memory = MemorySaver()

app = builder.compile(checkpointer=memory)


# ==========================================
# Synthetic findings for testing only
# ==========================================

state = {
    "evaluation_feedback": "PASS",
    "approval_status": "pending",
    "findings": [
        {
            "clause_id": "C-001",
            "text": "Original test clause.",
            "risk_level": "high",
            "reason": "Synthetic test risk.",
            "sources": [],
            "proposed_revision": "Revised test clause."
        }
    ]
}


# ==========================================
# Test 1: Approval
# ==========================================

config = {
    "configurable": {
        "thread_id": "approval-test"
    }
}

result = app.invoke(state, config=config)

assert result.get("__interrupt__")

print("Workflow interrupted successfully.")
print(result["__interrupt__"][0].value)

result = app.invoke(
    Command(resume="approve"),
    config=config
)

assert result["approval_status"] == "approved"

print("\nTEST 1: Human Approval - PASSED")


# ==========================================
# Test 2: Rejection
# ==========================================

config = {
    "configurable": {
        "thread_id": "rejection-test"
    }
}

result = app.invoke(state, config=config)

assert result.get("__interrupt__")

result = app.invoke(
    Command(resume="reject"),
    config=config
)

assert result["approval_status"] == "rejected"

print("TEST 2: Human Rejection - PASSED")


# ==========================================
# Test 3: No changes
# ==========================================

config = {
    "configurable": {
        "thread_id": "no-changes-test"
    }
}

result = app.invoke({
    "evaluation_feedback": "PASS",
    "findings": []
}, config=config)

assert result["approval_status"] == "not_required"

print("TEST 3: No Changes Required - PASSED")


# ==========================================
# Test 4: Failed evaluation
# ==========================================

config = {
    "configurable": {
        "thread_id": "failed-evaluation-test"
    }
}

result = app.invoke({
    "evaluation_feedback": "FAIL",
    "findings": state["findings"]
}, config=config)

assert result["approval_status"] == "blocked"

print("TEST 4: Block Unverified Results - PASSED")


print("\nALL HUMAN REVIEW TESTS PASSED!")