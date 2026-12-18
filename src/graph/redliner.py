import re

from src.graph.state import GraphState


# ==========================================
# Contract Redliner Node
# ==========================================

def contract_redliner_node(state: GraphState) -> dict:

    original_contract = state.get("contract_text", "")

    approval_status = state.get("approval_status", "")

    evaluation = state.get("evaluation_feedback", "")

    findings = state.get("findings", [])

    # Prevent unauthorized changes.
    if approval_status != "approved" or evaluation != "PASS":

        return {
            "redlined_contract": original_contract,
            "answer": "No approved changes were applied."
        }

    selected = state.get("approved_clause_ids")

    if selected is not None:

        eligible = [
            finding.get("clause_id")
            for finding in findings
            if finding.get("risk_level") in [
                "low", "medium", "high"
            ]
            and finding.get("proposed_revision", "").strip()
        ]

        if (
            not isinstance(selected, list)
            or not selected
            or any(not isinstance(item, str) for item in selected)
            or len(selected) != len(set(selected))
            or any(eligible.count(item) != 1 for item in selected)
        ):
            return {
                "redlined_contract": original_contract,
                "answer": "Invalid selection. No changes applied."
            }

    replacements = []

    # Prepare approved replacements.
    for finding in findings:

        if (
            selected is not None
            and finding.get("clause_id") not in selected
        ):
            continue

        original_text = finding.get("text", "")

        proposed_revision = finding.get("proposed_revision", "")

        risk_level = finding.get("risk_level")

        if risk_level not in ["low", "medium", "high"]:
            continue

        if not proposed_revision.strip():
            continue

        if not original_text.strip():
            return {
                "redlined_contract": original_contract,
                "answer": "Original clause text is missing."
            }

        # Support Windows and Unix line endings.
        pattern = r"\r?\n".join(
            re.escape(line)
            for line in original_text.split("\n")
        )

        matches = list(re.finditer(
            f"(?=({pattern}))",
            original_contract
        ))

        # Prevent incorrect or ambiguous replacements.
        if len(matches) != 1:

            return {
                "redlined_contract": original_contract,
                "answer": (
                    "Unable to identify the original clause uniquely. "
                    "Manual review required. No changes were applied."
                )
            }

        start, end = matches[0].span(1)

        replacements.append(
            (start, end, proposed_revision)
        )

    # Check for overlapping replacements.
    replacements.sort(key=lambda item: item[0])

    for i in range(1, len(replacements)):

        if replacements[i][0] < replacements[i - 1][1]:

            return {
                "redlined_contract": original_contract,
                "answer": "Overlapping revisions. No changes were applied."
            }

    # Apply approved changes from bottom to top.
    revised_contract = original_contract

    for start, end, revision in reversed(replacements):

        revised_contract = (
            revised_contract[:start]
            + revision
            + revised_contract[end:]
        )

    return {
        "redlined_contract": revised_contract,
        "answer": (
            f"Contract revision completed. "
            f"{len(replacements)} approved changes applied."
        )
    }