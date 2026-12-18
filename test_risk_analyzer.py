import json
from unittest.mock import Mock, patch
from langchain_core.documents import Document
from src.graph import audit_nodes

state = {
    "contract_text": "Synthetic contract.",
    "clauses": [{
        "clause_id": "C-001",
        "section": "Termination",
        "text": "Original test clause."
    }]
}

law_doc = Document(
    page_content="Synthetic legal evidence.",
    metadata={"source": "Mock Law", "source_type": "law"}
)

def run_test(name, docs, response, expected):

    law = Mock()
    law.invoke.return_value = docs

    template = Mock()
    template.invoke.return_value = []

    llm = Mock()
    llm.invoke.return_value.content = response

    with patch.object(
        audit_nodes,
        "get_audit_retrievers",
        return_value=(law, template)
    ), patch.object(
        audit_nodes,
        "get_analysis_llm",
        return_value=llm
    ):
        result = audit_nodes.risk_analyzer_node(state)

    assert result["findings"][0]["risk_level"] == expected

    if llm.invoke.called:
        payload = json.loads(llm.invoke.call_args.args[0][1][1])
        assert payload["full_contract"] == state["contract_text"]

    print(name + ": PASSED")

def response(evidence_id):
    return json.dumps({
        "risk_level": "high",
        "reason": "Synthetic test reason.",
        "evidence_ids": [evidence_id],
        "proposed_revision": "Synthetic revision."
    })

run_test("Valid Analysis", [law_doc], response("E-1"), "high")
run_test("Missing Evidence", [], "", "insufficient_evidence")
run_test("Invalid Citation", [law_doc], response("E-99"), "insufficient_evidence")
run_test("Invalid JSON", [law_doc], "Invalid JSON", "insufficient_evidence")

print("ALL RISK ANALYZER TESTS PASSED!")
