from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from src.graph.state import GraphState

from src.graph.audit_nodes import (
    clause_extractor_node,
    risk_analyzer_node
)

from src.graph.evaluator import evaluator_node

from src.graph.query_rewriter import (
    query_rewriter_node,
    route_after_evaluation
)

from src.graph.human_review import human_review_node

from src.graph.redliner import contract_redliner_node

from src.graph.conversation_nodes import (
    general_node,
    out_of_scope_node
)


# ==========================================
# 1. Initialize Request
# ==========================================

def initialize_node(state: GraphState) -> dict:

    return {
        "retry_count": 0,
        "max_retries": 3,
        "clauses": [],
        "findings": [],
        "retrieved_docs": [],
        "retrieval_query": "",
        "evaluation_feedback": "",
        "approval_status": "pending",
        "approved_clause_ids": None,
        "redlined_contract": "",
        "answer": ""
    }


# ==========================================
# 2. Intent Router
# ==========================================

def router_node(state: GraphState) -> dict:

    contract = state.get("contract_text", "")

    # An uploaded contract enters the audit path.
    if isinstance(contract, str) and contract.strip():

        return {
            "intent": "contract_audit"
        }

    user_query = state.get("user_query", "").strip()

    if not user_query:
        return {"intent": "general"}

    # Reuse Member 1's intent router.
    from src.graph.routing import intent_router_node

    return intent_router_node(state)


def route_intent(state: GraphState) -> str:

    return state["intent"]


# ==========================================
# 3. Reuse Legal Q&A
# ==========================================

def legal_question_node(state: GraphState) -> dict:

    from src.graph.routing import legal_qa_node

    return legal_qa_node(state)


# ==========================================
# 4. Clause Extraction Routing
# ==========================================

def route_after_extraction(state: GraphState) -> str:

    if state.get("clauses"):
        return "analyze"

    return "empty"


def empty_contract_node(state: GraphState) -> dict:

    return {
        "approval_status": "blocked",
        "answer": "Please provide a readable employment contract."
    }


# ==========================================
# 5. Insufficient Evidence
# ==========================================

def insufficient_evidence_node(state: GraphState) -> dict:

    return {
        "approval_status": "blocked",

        "redlined_contract": state.get("contract_text", ""),

        "answer": (
            "The available evidence was insufficient after "
            "the maximum number of retries. "
            "Manual legal review is required. "
            "No contract changes were applied."
        )
    }


# ==========================================
# 6. Human Decision Routing
# ==========================================

def route_after_review(state: GraphState) -> str:

    if state.get("approval_status") == "approved":
        return "redline"

    return "finish"


def finish_review_node(state: GraphState) -> dict:

    status = state.get("approval_status")

    if status == "rejected":

        answer = "Changes rejected. Original contract preserved."

    elif status == "not_required":

        answer = "Review completed. No changes proposed."

    else:

        answer = "No authorized changes were applied."

    return {
        "redlined_contract": state.get("contract_text", ""),
        "answer": answer
    }


# ==========================================
# 7. Build LangGraph Workflow
# ==========================================

def build_workflow():

    workflow = StateGraph(GraphState)

    # Register all nodes.
    workflow.add_node("initialize", initialize_node)
    workflow.add_node("router", router_node)

    workflow.add_node("contract_audit", clause_extractor_node)
    workflow.add_node("legal_qa", legal_question_node)
    workflow.add_node("general", general_node)
    workflow.add_node("out_of_scope", out_of_scope_node)

    workflow.add_node("risk_analyzer", risk_analyzer_node)
    workflow.add_node("evaluator", evaluator_node)
    workflow.add_node("query_rewriter", query_rewriter_node)

    workflow.add_node("human_review", human_review_node)
    workflow.add_node("redliner", contract_redliner_node)

    workflow.add_node("empty_contract", empty_contract_node)
    workflow.add_node(
        "insufficient_evidence",
        insufficient_evidence_node
    )

    workflow.add_node("finish_review", finish_review_node)

    # Start the workflow.
    workflow.add_edge(START, "initialize")
    workflow.add_edge("initialize", "router")

    # Intent routing.
    workflow.add_conditional_edges(
        "router",
        route_intent,
        {
            "contract_audit": "contract_audit",
            "legal_qa": "legal_qa",
            "general": "general",
            "out_of_scope": "out_of_scope"
        }
    )

    # Simple conversation paths.
    workflow.add_edge("legal_qa", END)
    workflow.add_edge("general", END)
    workflow.add_edge("out_of_scope", END)

    # Contract audit path.
    workflow.add_conditional_edges(
        "contract_audit",
        route_after_extraction,
        {
            "analyze": "risk_analyzer",
            "empty": "empty_contract"
        }
    )

    workflow.add_edge("empty_contract", END)

    workflow.add_edge("risk_analyzer", "evaluator")

    # Self-correction loop.
    workflow.add_conditional_edges(
        "evaluator",
        route_after_evaluation,
        {
            "review": "human_review",
            "rewrite": "query_rewriter",
            "insufficient_evidence": "insufficient_evidence"
        }
    )

    workflow.add_edge("query_rewriter", "risk_analyzer")

    workflow.add_edge("insufficient_evidence", END)

    # Human approval.
    workflow.add_conditional_edges(
        "human_review",
        route_after_review,
        {
            "redline": "redliner",
            "finish": "finish_review"
        }
    )

    workflow.add_edge("redliner", END)

    workflow.add_edge("finish_review", END)

    # Checkpointing.
    memory = MemorySaver()

    return workflow.compile(checkpointer=memory)


# ==========================================
# 8. Compiled Application
# ==========================================

app = build_workflow()