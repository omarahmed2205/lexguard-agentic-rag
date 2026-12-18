import json
import sys
from uuid import uuid4

from langgraph.types import Command
from src.graph.workflow import app


def new_config():

    return {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }


def test_query(title, query, expected_intent):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    result = app.invoke({
        "user_query": query,
        "contract_text": ""
    }, config=new_config())

    print("User Query:", query)
    print("Detected Intent:", result["intent"])
    print("Answer:", result.get("answer"))

    assert result["intent"] == expected_intent
    assert result.get("answer")

    print("TEST PASSED")


def main():

    # ==========================================
    # Test 1: General
    # ==========================================

    test_query(
        "TEST 1: GENERAL",
        "Hello",
        "general"
    )

    # ==========================================
    # Test 2: Out of Scope
    # ==========================================

    test_query(
        "TEST 2: OUT OF SCOPE",
        "Who won the football match?",
        "out_of_scope"
    )

    # ==========================================
    # Test 3: Legal Question
    # ==========================================

    test_query(
        "TEST 3: LEGAL Q&A",
        "What are the rules for employment termination?",
        "legal_qa"
    )

    # ==========================================
    # Test 4: Complete Contract Audit
    # ==========================================

    print("\n" + "=" * 60)
    print("TEST 4: COMPLETE CONTRACT AUDIT")
    print("=" * 60)

    # Synthetic contract for testing only.
    contract = """
## Termination

The employer may terminate the employment contract
at any time without notice.
"""

    config = new_config()

    result = app.invoke({
        "user_query": "Review this employment contract.",
        "contract_text": contract
    }, config=config)

    assert result["intent"] == "contract_audit"

    print("Detected Intent:", result["intent"])

    print("Retry Count:", result.get("retry_count"))

    print("Evaluation:", result.get("evaluation_feedback"))

    # ==========================================
    # Human Approval
    # ==========================================

    if result.get("__interrupt__"):

        print("\nHUMAN APPROVAL REQUIRED")

        review = result["__interrupt__"][0].value

        print(json.dumps(
            review,
            indent=2,
            ensure_ascii=False
        ))

        decision = input(
            "\nApprove proposed changes? (yes/no): "
        ).strip().lower()

        while decision not in ["yes", "no"]:

            decision = input(
                "Please enter yes or no: "
            ).strip().lower()

        result = app.invoke(
            Command(resume=decision),
            config=config
        )

        if decision == "no":

            assert result["approval_status"] == "rejected"

            assert result["redlined_contract"] == contract

    else:

        print("\nNo approval request was generated.")

    # ==========================================
    # Final Results
    # ==========================================

    print("\n" + "=" * 60)
    print("FINAL AUDIT RESULT")
    print("=" * 60)

    print("Approval Status:", result.get("approval_status"))

    print("Answer:", result.get("answer"))

    print("\nOriginal Contract:")
    print(contract)

    print("\nFinal Contract:")
    print(result.get("redlined_contract"))

    status = result.get("approval_status")

    if status in ["blocked", "rejected", "not_required"]:

        assert result["redlined_contract"] == contract

    if status == "approved":

        if result.get("redlined_contract") == contract:
            print("REVIEW REQUIRED: No revision was applied.")
        else:
            print("APPROVED REVISION APPLIED")

    elif status == "blocked":

        print("REVIEW REQUIRED: Insufficient evidence.")

    print("\nEND-TO-END EXECUTION COMPLETED")


# ==========================================
# Close Qdrant Connection
# ==========================================

def cleanup():

    routing = sys.modules.get("src.graph.routing")

    if routing is not None:

        get_retriever = routing.get_law_retriever

        if get_retriever.cache_info().currsize:

            retriever = get_retriever()

            retriever.vectorstore.client.close()

            get_retriever.cache_clear()


if __name__ == "__main__":

    try:
        main()

    finally:
        cleanup()