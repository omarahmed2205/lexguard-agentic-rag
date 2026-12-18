from langgraph.types import interrupt

from src.graph.state import GraphState


# ==========================================
# Human-in-the-Loop Node
# ==========================================

def human_review_node(state: GraphState) -> dict:

    evaluation = state.get("evaluation_feedback", "")

    # Never approve unverified findings.
    if evaluation != "PASS":
        return {
            "approval_status": "blocked"
        }

    findings = state.get("findings", [])

    proposed_changes = []

    for finding in findings:

        revision = finding.get("proposed_revision", "")

        risk_level = finding.get("risk_level")

        if revision.strip() and risk_level in ["low", "medium", "high"]:

            proposed_changes.append({
                "clause_id": finding["clause_id"],
                "original_text": finding["text"],
                "risk_level": finding["risk_level"],
                "reason": finding["reason"],
                "sources": finding["sources"],
                "proposed_revision": revision
            })

    # No changes require approval.
    if not proposed_changes:
        return {
            "approval_status": "not_required"
        }

    # Pause the graph and request approval.
    decision = interrupt({
        "message": "Do you approve the proposed changes?",
        "changes": proposed_changes,
        "options": ["approve", "reject"]
    })

    # Apply the human decision.
    if isinstance(decision, str):

        decision = decision.strip().lower()

    if decision in ["approve", "yes"]:

        return {
            "approval_status": "approved"
        }

    if decision in ["reject", "no"]:

        return {
            "approval_status": "rejected"
        }

    # Invalid input must never approve a change.
    return {
        "approval_status": "invalid_decision"
    }