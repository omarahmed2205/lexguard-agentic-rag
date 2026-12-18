import sys
from uuid import uuid4

from langgraph.types import Command
from src.graph.workflow import app


# Synthetic contract scenarios for testing.
cases = {

    "clean": """
## Employment Terms
The employee receives an agreed monthly salary.
Working hours, leave and termination are subject
to applicable Egyptian labor law.
""",

    "hours": """
## Working Hours
The employee must work 16 hours every day
without breaks or overtime compensation.
""",

    "probation": """
## Probation Period
The employee will remain under probation
for twelve months.
""",

    "leave": """
## Annual Leave
The employee is not entitled to any annual leave.
""",

    "termination": """
## Termination
The employer may terminate the employment contract
at any time without notice.
""",

    "wages": """
## Wages
The employer will determine the employee's salary
whenever it considers appropriate.
""",

    "missing": """
## Employment Agreement
The employer agrees to employ the employee.
"""
}


def run_case(name):

    contract = cases[name]

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }

    print("\n" + "=" * 60)
    print("TEST CASE:", name.upper())
    print("=" * 60)

    result = app.invoke({
        "user_query": "Review this employment contract.",
        "contract_text": contract
    }, config=config)

    assert result["intent"] == "contract_audit"

    print("Evaluation:", result.get("evaluation_feedback"))
    print("Retries:", result.get("retry_count"))

    findings = result.get("findings", [])

    for finding in findings:

        print("\nClause:", finding["clause_id"])
        print("Risk Level:", finding["risk_level"])
        print("Reason:", finding["reason"])

        print("Sources:")

        for source in finding.get("sources", []):

            print(
                source.get("source"),
                "Article:",
                source.get("article_number")
            )

    # Reject proposed changes during acceptance testing.
    if result.get("__interrupt__"):

        result = app.invoke(
            Command(resume="reject"),
            config=config
        )

        assert result["approval_status"] == "rejected"

    assert result["redlined_contract"] == contract

    print("\nFinal Status:", result.get("approval_status"))

    print("Contract preservation: PASSED")

    risks = [
        finding["risk_level"]
        for finding in findings
    ]

    if result.get("evaluation_feedback") != "PASS":

        print("REVIEW REQUIRED: Evaluation did not pass.")

    elif name == "clean":

        if risks and all(risk == "none" for risk in risks):
            print("No risk detected in this baseline example.")
        else:
            print("REVIEW REQUIRED: Baseline risks detected.")

    elif any(risk in ["low", "medium", "high"] for risk in risks):

        print("Risk detection: OBSERVED")

    else:

        print("REVIEW REQUIRED: Expected risk not detected.")


def cleanup():

    routing = sys.modules.get("src.graph.routing")

    if routing is not None:

        get_retriever = routing.get_law_retriever

        if get_retriever.cache_info().currsize:

            retriever = get_retriever()

            retriever.vectorstore.client.close()

            get_retriever.cache_clear()


if __name__ == "__main__":

    selected = sys.argv[1:] or list(cases)

    try:

        for name in selected:

            if name not in cases:
                raise ValueError(f"Unknown test case: {name}")

            run_case(name)

        print("\nACCEPTANCE TEST EXECUTION COMPLETED")

    finally:

        cleanup()