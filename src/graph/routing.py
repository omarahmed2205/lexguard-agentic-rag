import json
from functools import lru_cache

from src.graph.llm import get_router_llm, get_qa_llm
from src.graph.prompts import (
    INTENT_ROUTER_PROMPT,
    LEGAL_QA_PROMPT
)
from src.graph.state import GraphState
from src.ingestion.vector_store import get_retriever

# ==========================================
# 1. Intent Router Chain
# ==========================================

router_chain = INTENT_ROUTER_PROMPT | get_router_llm()


# ==========================================
# 2. Intent Router Node
# ==========================================

def intent_router_node(state: GraphState) -> dict:

    user_query = state.get("user_query", "").strip()

    if not user_query:
        raise ValueError("user_query cannot be empty.")

    # Send the user query to the LLM
    response = router_chain.invoke({
        "user_query": user_query
    })

    # Parse the LLM JSON response
    try:
        result = json.loads(response.content)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Router returned invalid JSON: {response.content}"
        ) from error

    # Validate the returned intent
    valid_intents = {
        "contract_audit",
        "legal_qa",
        "general",
        "out_of_scope"
    }

    intent = result.get("intent")
    retrieval_query = result.get("retrieval_query")

    if intent not in valid_intents:
        raise ValueError(f"Invalid intent returned: {intent}")

    if not isinstance(retrieval_query, str):
        raise ValueError("retrieval_query must be a string.")

    # Return partial GraphState update
    return {
        "intent": intent,
        "retrieval_query": retrieval_query
    }

# ==========================================
# 3. Conditional Routing
# ==========================================

def route_by_intent(state: GraphState) -> str:
    """
    Determine the next graph node based on the detected intent.
    """

    intent = state.get("intent")

    routes = {
        "contract_audit": "contract_audit",
        "legal_qa": "legal_qa",
        "general": "general",
        "out_of_scope": "out_of_scope"
    }

    if intent not in routes:
        raise ValueError(
            f"Cannot route unknown intent: {intent}"
        )

    return routes[intent]

@lru_cache(maxsize=1)
def get_law_retriever():
    return get_retriever(k=4, source_type="law")


def format_legal_context(documents):
    context_parts = []

    for doc in documents:
        article_number = doc.metadata.get(
            "article_number", "Unknown"
        )

        page_start = doc.metadata.get("page_start", "Unknown")
        page_end = doc.metadata.get("page_end", page_start)

        source = doc.metadata.get("source", "Unknown source")

        context_parts.append(
            f"Source: {source}\n"
            f"Article: {article_number}\n"
            f"Pages: {page_start}-{page_end}\n"
            f"Content:\n{doc.page_content}"
        )

    return "\n\n---\n\n".join(context_parts)


def legal_qa_node(state: GraphState) -> dict:
    user_query = state.get("user_query", "").strip()

    if not user_query:
        raise ValueError("user_query cannot be empty.")

    # 1. Retrieve relevant legal documents
    retriever = get_law_retriever()
    documents = retriever.invoke(user_query)

    # 2. Handle empty retrieval
    if not documents:
        return {
            "retrieved_docs": [],
            "answer": (
                "I could not find sufficient information "
                "in the available legal knowledge base."
            )
        }

    # 3. Prepare retrieved context
    context = format_legal_context(documents)

    # 4. Generate grounded legal answer
    qa_chain = LEGAL_QA_PROMPT | get_qa_llm()

    response = qa_chain.invoke({
        "user_query": user_query,
        "context": context
    })

    # 5. Return updates to GraphState
    return {
        "retrieved_docs": documents,
        "answer": response.content
    }
