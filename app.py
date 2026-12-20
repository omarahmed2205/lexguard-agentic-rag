import streamlit as st
from uuid import uuid4
from io import BytesIO
from dotenv import load_dotenv
from langgraph.types import Command
from pypdf import PdfReader
from docx import Document

load_dotenv()

from src.graph.workflow import build_workflow


# ==========================================
# 1. Page Configuration
# ==========================================

st.set_page_config(
    page_title="LexGuard AI",
    page_icon="⚖️",
    layout="wide"
)


# ==========================================
# 2. Session State
# ==========================================

defaults = {
    "graph": None,
    "config": None,
    "result": {},
    "trace": [],
    "pending": None,
    "error_message": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 3. Contract Loading
# ==========================================

def read_contract(file):

    extension = file.name.split(".")[-1].lower()
    content = file.getvalue()

    if extension in ["txt", "md"]:
        return content.decode("utf-8-sig")

    if extension == "pdf":
        reader = PdfReader(BytesIO(content))

        return "\n\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    if extension == "docx":
        document = Document(BytesIO(content))

        parts = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        for table in document.tables:
            for row in table.rows:
                parts.append(
                    " | ".join(
                        cell.text for cell in row.cells
                    )
                )

        return "\n\n".join(parts)

    raise ValueError("Unsupported file type.")


# ==========================================
# 4. Graph Execution
# ==========================================

def execute_graph(graph_input):

    st.session_state.error_message = ""
    progress = st.empty()

    try:

        for update in st.session_state.graph.stream(
            graph_input,
            config=st.session_state.config,
            stream_mode="updates"
        ):

            for node, output in update.items():

                entry = {"node": node}

                if isinstance(output, dict):
                    for key in [
                        "intent",
                        "retry_count",
                        "evaluation_feedback",
                        "retrieval_query",
                        "approval_status"
                    ]:
                        if key in output:
                            entry[key] = output[key]

                st.session_state.trace.append(entry)

                progress.info(
                    f"Execution: {node}"
                )

        snapshot = st.session_state.graph.get_state(
            st.session_state.config
        )

        st.session_state.result = dict(snapshot.values)
        st.session_state.pending = None

        for task in snapshot.tasks:

            if task.interrupts:
                st.session_state.pending = (
                    task.interrupts[0].value
                )
                break

        progress.empty()

    except Exception as error:

        st.session_state.pending = None
        st.session_state.result = {}

        st.session_state.error_message = (
            f"Execution failed: {type(error).__name__}. "
            "Please start a new request."
        )

        progress.empty()


# ==========================================
# 5. Start New Request
# ==========================================

def start_request(query, contract_text=""):

    if st.session_state.graph is None:
        st.session_state.graph = build_workflow()

    st.session_state.config = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 50
    }

    st.session_state.result = {}
    st.session_state.trace = []
    st.session_state.pending = None

    execute_graph({
        "user_query": query,
        "contract_text": contract_text
    })


# ==========================================
# 6. Human Approval
# ==========================================

def resume_request(decision):

    if st.session_state.pending is None:
        return

    execute_graph(
        Command(resume=decision)
    )


# ==========================================
# 7. Legal Sources
# ==========================================

def display_sources(sources):

    for source in sources:

        st.write(
            f"Source: {source.get('source', 'Unknown')}"
        )

        if source.get("article_number"):
            st.caption(
                f"Article: {source['article_number']}"
            )

        if source.get("page_start") is not None:
            st.caption(
                f"Page: {source['page_start']}"
            )


# ==========================================
# 8. Risk Findings
# ==========================================

def display_findings(findings):

    for finding in findings:

        risk = finding.get("risk_level", "unknown")

        title = (
            f"{finding.get('clause_id', '')} | "
            f"{finding.get('section', '')} | "
            f"{risk.upper()}"
        )

        with st.expander(title):

            if risk == "high":
                st.error("HIGH RISK")

            elif risk == "medium":
                st.warning("MEDIUM RISK")

            elif risk == "low":
                st.info("LOW RISK")

            elif risk == "insufficient_evidence":
                st.warning("INSUFFICIENT EVIDENCE")

            else:
                st.write(f"Risk: {risk}")

            st.markdown("**Original Clause**")
            st.text(finding.get("text", ""))

            st.markdown("**Risk Explanation**")
            st.write(finding.get("reason", ""))

            st.markdown("**Legal Sources**")
            display_sources(
                finding.get("sources", [])
            )

            revision = finding.get(
                "proposed_revision", ""
            )

            if revision:
                st.markdown("**Proposed Revision**")
                st.text(revision)


# ==========================================
# 9. Sidebar
# ==========================================

with st.sidebar:

    st.title("⚖️ LexGuard AI")

    st.caption("Contract Risk Auditor")

    mode = st.radio(
        "Select Mode",
        ["Contract Audit", "Legal Q&A"]
    )

    st.divider()

    st.markdown("### System Components")

    st.write("✓ Retrieval-Augmented Generation")
    st.write("✓ Intent Routing")
    st.write("✓ Clause Extraction")
    st.write("✓ Risk Analysis")
    st.write("✓ Self-Correction")
    st.write("✓ Human-in-the-Loop")

    st.divider()

    st.caption(
        "Educational project. Results require "
        "professional legal review."
    )


# ==========================================
# 10. Main Interface
# ==========================================

st.title("LexGuard AI")

st.write(
    "Employment Contract Review & Legal Assistant"
)

pending = st.session_state.pending is not None

if mode == "Contract Audit":

    st.subheader("Contract Input")

    st.warning(
        "Contract text is processed using an external AI API. "
        "Use synthetic or anonymized contracts."
    )

    input_method = st.radio(
        "Input Method",
        ["Upload Contract", "Paste Contract"],
        horizontal=True,
        disabled=pending
    )

    contract_text = ""

    if input_method == "Upload Contract":

        uploaded_file = st.file_uploader(
            "Upload employment contract",
            type=["pdf", "docx", "txt", "md"],
            disabled=pending
        )

        if uploaded_file:

            try:

                contract_text = read_contract(
                    uploaded_file
                )

                if not contract_text.strip():

                    st.warning(
                        "No readable text was extracted."
                    )

                else:

                    with st.expander("Contract Preview"):
                        st.text(contract_text)

            except Exception:
                st.error("Unable to read the file.")

    else:

        contract_text = st.text_area(
            "Paste contract text",
            height=250,
            disabled=pending
        )

    if st.button(
        "Analyze Contract",
        type="primary",
        disabled=(
            pending or not contract_text.strip()
        )
    ):

        start_request(
            "Audit this employment contract.",
            contract_text
        )

        st.rerun()

else:

    st.subheader("Legal Question & Answer")

    question = st.text_area(
        "Enter your question",
        height=100,
        disabled=pending
    )

    if st.button(
        "Ask LexGuard",
        type="primary",
        disabled=pending or not question.strip()
    ):

        start_request(question)

        st.rerun()


# ==========================================
# 11. Error Handling
# ==========================================

if st.session_state.error_message:

    st.error(
        st.session_state.error_message
    )


# ==========================================
# 12. Results Dashboard
# ==========================================

result = st.session_state.result

if result:

    st.divider()
    st.subheader("Analysis Results")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Detected Intent",
        result.get("intent", "-")
    )

    col2.metric(
        "Retry Count",
        result.get("retry_count", 0)
    )

    evaluation = result.get(
        "evaluation_feedback", ""
    )

    col3.metric(
        "Evaluation",
        evaluation.split(":")[0] or "N/A"
    )

    if evaluation:
        st.write("Evaluator Feedback:", evaluation)

    if result.get("answer"):
        st.info(result["answer"])

    findings = result.get("findings", [])

    if findings:

        st.subheader("Clause Risk Analysis")

        high = sum(
            f.get("risk_level") == "high"
            for f in findings
        )

        medium = sum(
            f.get("risk_level") == "medium"
            for f in findings
        )

        low = sum(
            f.get("risk_level") == "low"
            for f in findings
        )

        other = len(findings) - high - medium - low

        columns = st.columns(5)

        columns[0].metric("Total", len(findings))
        columns[1].metric("High", high)
        columns[2].metric("Medium", medium)
        columns[3].metric("Low", low)
        columns[4].metric("Other", other)

        display_findings(findings)


# ==========================================
# 13. Human-in-the-Loop
# ==========================================

if st.session_state.pending is not None:

    st.divider()

    st.subheader("Human Approval Required")

    st.warning(
        "The workflow is paused. Review all proposed "
        "changes before making your decision."
    )

    review_data = st.session_state.pending

    selected_ids = []

    thread_id = st.session_state.config[
        "configurable"
    ]["thread_id"]

    for change in review_data.get("changes", []):

        clause_id = change.get("clause_id")

        if st.checkbox(
            f"Approve revision for {clause_id}",
            key=f"{thread_id}_{clause_id}"
        ):
            selected_ids.append(clause_id)

        with st.expander(
            change.get("clause_id", "Clause"),
            expanded=True
        ):

            left, right = st.columns(2)

            with left:

                st.markdown("**Original Clause**")
                st.text(
                    change.get("original_text", "")
                )

            with right:

                st.markdown("**Proposed Revision**")
                st.text(
                    change.get("proposed_revision", "")
                )

            st.write(change.get("reason", ""))

            display_sources(
                change.get("sources", [])
            )

    approve_col, reject_col = st.columns(2)

    with approve_col:

        if st.button(
            f"Apply Selected Changes ({len(selected_ids)})",
            type="primary",
            disabled=not selected_ids
        ):

            resume_request({
                "approved_clause_ids": selected_ids
            })
            st.rerun()

    with reject_col:

        if st.button("Reject All Changes"):

            resume_request("reject")
            st.rerun()


# ==========================================
# 14. Final Contract
# ==========================================

if result.get("redlined_contract"):

    st.divider()
    st.subheader("Final Contract")

    st.write(
        "Approval Status:",
        result.get("approval_status", "")
    )

    final_contract = result["redlined_contract"]

    if final_contract == result.get("contract_text", ""):
        st.info("Original contract preserved.")

    with st.expander("View Resulting Contract"):

        st.text(final_contract)

    st.download_button(
        label="Download Contract",
        data=final_contract.encode("utf-8"),
        file_name="lexguard_contract.txt",
        mime="text/plain"
    )


# ==========================================
# 15. Execution Trace
# ==========================================


if st.session_state.trace:

    st.divider()
    st.subheader("Workflow Execution")

    trace = st.session_state.trace

    def node_label(entry):

        node = entry.get("node", "")

        if node == "__interrupt__":
            return "Human Approval - Paused"

        label = node.replace("_", " ").title()

        feedback = str(
            entry.get("evaluation_feedback", "")
        ).strip().upper()

        if "evaluator" in node:

            if feedback == "PASS":
                label += " (PASS)"

            elif feedback.startswith("FAIL"):
                label += " (FAIL)"

        return label

    if st.session_state.error_message:
        st.error("Execution failed.")

    elif st.session_state.pending is not None:
        st.warning("Waiting for human approval.")

    elif st.session_state.result.get(
        "approval_status"
    ) == "blocked":
        st.warning("Audit blocked: evidence not verified.")

    else:
        st.success("Workflow execution completed.")

    st.markdown(
        " **->** ".join(
            f"**{node_label(entry)}**"
            for entry in trace
        )
    )

    with st.expander("Detailed Execution Trace"):

        for index, entry in enumerate(trace, start=1):

            st.markdown(
                f"**Step {index}: {node_label(entry)}**"
            )

            for key, value in entry.items():

                if key != "node":
                    st.write(f"{key}: {value}")

            st.divider()
