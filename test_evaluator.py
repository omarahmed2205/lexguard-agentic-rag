from src.graph.audit_nodes import (
    clause_extractor_node,
    risk_analyzer_node
)

from src.graph.evaluator import evaluator_node


contract = """
## Termination

The employer may terminate the employment
contract at any time without notice.
"""


state = {
    "contract_text": contract,
    "retry_count": 0,
    "max_retries": 3
}


print("\n" + "=" * 60)
print("STEP 1: CLAUSE EXTRACTION")
print("=" * 60)

state.update(clause_extractor_node(state))


print("\n" + "=" * 60)
print("STEP 2: RISK ANALYSIS")
print("=" * 60)

state.update(risk_analyzer_node(state))


print("\n" + "=" * 60)
print("STEP 3: EVALUATOR")
print("=" * 60)

state.update(evaluator_node(state))


print("\n" + "=" * 60)
print("EVALUATION RESULT")
print("=" * 60)

print(state["evaluation_feedback"])


if state["evaluation_feedback"] == "PASS":

    print("\nEvaluation passed.")
    print("Ready for human review.")

else:

    print("\nEvaluation failed.")
    print("Query rewriting required.")