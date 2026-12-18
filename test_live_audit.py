import json

from src.graph.audit_nodes import (
    clause_extractor_node,
    risk_analyzer_node
)


# Synthetic contract for integration testing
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

for clause in state["clauses"]:
    print(json.dumps(clause, indent=2, ensure_ascii=False))


print("\n" + "=" * 60)
print("STEP 2: RETRIEVAL AND RISK ANALYSIS")
print("=" * 60)

state.update(risk_analyzer_node(state))


print("\n" + "=" * 60)
print("STEP 3: RETRIEVED DOCUMENTS")
print("=" * 60)

documents = state["retrieved_docs"]

print("Total documents:", len(documents))

for doc in documents:
    print("\nSource:", doc.metadata.get("source"))
    print("Source Type:", doc.metadata.get("source_type"))
    print("Article:", doc.metadata.get("article_number"))
    print("Evidence ID:", doc.metadata.get("evidence_id"))


print("\n" + "=" * 60)
print("STEP 4: RISK ANALYSIS RESULTS")
print("=" * 60)

for finding in state["findings"]:
    print(json.dumps(finding, indent=2, ensure_ascii=False))


print("\n" + "=" * 60)
print("STEP 5: VALIDATION")
print("=" * 60)

assert len(state["clauses"]) == 1

assert len(state["findings"]) == 1

assert documents, "No documents retrieved."

assert any(
    doc.metadata.get("source_type") == "law"
    for doc in documents
), "No legal documents retrieved."


finding = state["findings"][0]

if finding["risk_level"] == "insufficient_evidence":
    print("REVIEW REQUIRED: Insufficient evidence.")
else:
    assert finding["sources"], "Missing source citations."
    print("LIVE INTEGRATION TEST PASSED!")