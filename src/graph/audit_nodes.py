
import re

from src.graph.state import GraphState


# Markdown headings: #, ##, ###, etc.
MARKDOWN_HEADING = re.compile(r"^\s*#{1,6}\s+(.+)$")

# Numbered clauses: 1. , 2) , ١. , etc.
NUMBERED_CLAUSE = re.compile(r"^\s*(\d+)[.)\-]\s+")

# English and Arabic article headings
ARTICLE_HEADING = re.compile(
    r"^\s*(?:Article|Clause|Section|البند|المادة)"
    r"\s+[\w]+(?:\s*[:.)\-]|\s*$)",
    re.IGNORECASE,
)


def clause_extractor_node(state: GraphState) -> dict:
    """Extract contract clauses while preserving original wording."""

    contract_text = state.get("contract_text", "")

    if not isinstance(contract_text, str) or not contract_text.strip():
        return {"clauses": []}

    clauses = []
    current_section = "General"
    paragraph_lines = []

    def save_clause():
        text = "\n".join(paragraph_lines).strip()

        if text:
            clauses.append({
                "clause_id": f"C-{len(clauses) + 1:03d}",
                "section": current_section,
                "text": text,
            })

        paragraph_lines.clear()

    for line in contract_text.splitlines():

        heading = MARKDOWN_HEADING.match(line)

        if heading:
            save_clause()
            current_section = heading.group(1).strip()

        elif NUMBERED_CLAUSE.match(line):
            save_clause()
            current_section = "Clause " + NUMBERED_CLAUSE.match(
                line
            ).group(1)
            paragraph_lines.append(line)

        elif ARTICLE_HEADING.match(line):
            save_clause()
            current_section = ARTICLE_HEADING.match(line).group().strip()
            paragraph_lines.append(line)

        elif not line.strip():
            save_clause()

        else:
            paragraph_lines.append(line)

    save_clause()

    return {"clauses": clauses}
