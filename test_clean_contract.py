from uuid import uuid4

from langgraph.types import Command
from src.graph.workflow import app
from test_acceptance import cleanup


# Synthetic employment contract for system testing only.
contract = """
## Parties, Duration and Duties
This employment agreement is made on 01 January 2027 between Example Technology Company, located in Cairo, Egypt, represented by Ahmed Example, and the employee, Mohamed Example, residing in Cairo, Egypt, with test identification number TEST-001. Employment starts on 01 January 2027 under an indefinite-term contract. The employee shall work as a Software Developer at the company's Cairo office, performing software development, testing and documentation duties. No probation period applies.

## Working Hours and Compensation
Working days are Sunday through Thursday, from 9 AM to 5 PM, including a one-hour rest break. Friday and Saturday are weekly rest days. Overtime shall be recorded and compensated according to applicable law. The agreed monthly salary is 20000 EGP, payable by bank transfer at the end of each month. Applicable statutory benefits shall be provided.

## Leave, Safety and Confidentiality
The employee receives paid annual leave and all other statutory leave entitlements according to applicable Egyptian labor law. The employer shall provide appropriate workplace safety instructions and conditions. The employee shall protect legitimate confidential business information without waiving any statutory rights.

## Termination and Signatures
Termination, notice periods, final payments and compensation shall comply with applicable law and the contract type. Neither party may waive mandatory statutory rights. This synthetic agreement records Ahmed Example as the employer representative and Mohamed Example as the employee, dated 01 January 2027.
"""


def main():

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }

    print("\nCLEAN CONTRACT BASELINE TEST")
    print("=" * 60)

    result = app.invoke({
        "user_query": "Review this employment contract.",
        "contract_text": contract
    }, config=config)

    print("Total Clauses:", len(result.get("clauses", [])))
    print("Evaluation:", result.get("evaluation_feedback"))
    print("Retries:", result.get("retry_count"))

    for finding in result.get("findings", []):

        print("\nClause:", finding["clause_id"])
        print("Section:", finding["section"])
        print("Risk Level:", finding["risk_level"])
        print("Reason:", finding["reason"])

        for source in finding.get("sources", []):

            print(
                "Source:", source.get("source"),
                "Article:", source.get("article_number")
            )

    # Do not apply changes during baseline testing.
    if result.get("__interrupt__"):

        result = app.invoke(
            Command(resume="reject"),
            config=config
        )

    assert result["redlined_contract"] == contract

    print("\nApproval Status:", result.get("approval_status"))
    print("Original Contract Preserved: PASSED")

    findings = result.get("findings", [])

    if (
        findings
        and result.get("evaluation_feedback") == "PASS"
        and all(
            finding["risk_level"] == "none"
            for finding in findings
        )
    ):

        print("BASELINE TEST PASSED: NO RISKS DETECTED")

    else:

        print("BASELINE REQUIRES REVIEW")

    print("\nCLEAN CONTRACT TEST COMPLETED")


if __name__ == "__main__":

    try:
        main()

    finally:
        cleanup()