
from typing import Annotated, Literal
from typing_extensions import TypedDict

from langchain_core.documents import Document
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


# Possible user intents
Intent = Literal[
    "contract_audit",
    "legal_qa",
    "general",
    "out_of_scope",
]


# Shared state passed between LangGraph nodes
class GraphState(TypedDict, total=False):

    # User input
    user_query: str
    contract_text: str

    # Routing
    intent: Intent

    # Retrieval
    retrieval_query: str
    retrieved_docs: list[Document]

    # Contract audit
    clauses: list[dict]
    findings: list[dict]

    # Self-correction loop
    retry_count: int
    max_retries: int
    evaluation_feedback: str

    # Outputs
    answer: str
    redlined_contract: str

    # Human-in-the-Loop
    approval_status: str
    approved_clause_ids: list[str] | None

    # Conversation history
    messages: Annotated[list[AnyMessage], add_messages]
