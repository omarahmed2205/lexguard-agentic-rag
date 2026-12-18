import re

from src.graph.state import GraphState


# ==========================================
# 1. Language Detection
# ==========================================

def is_arabic(text: str) -> bool:

    return bool(re.search(r"[\u0600-\u06FF]", text))


# ==========================================
# 2. General Node
# ==========================================

def general_node(state: GraphState) -> dict:

    user_query = state.get("user_query", "")

    if is_arabic(user_query):

        answer = (
            "أهلاً بك في LexGuard AI. "
            "يمكنني مساعدتك في مراجعة عقود العمل المصرية، "
            "واكتشاف المخاطر القانونية المحتملة، "
            "والإجابة عن الأسئلة المتعلقة بقانون العمل. "
            "كيف يمكنني مساعدتك؟"
        )

    else:

        answer = (
            "Welcome to LexGuard AI. "
            "I can help you review Egyptian employment contracts, "
            "identify potential legal risks, "
            "and answer Egyptian labor law questions. "
            "How can I help you?"
        )

    return {
        "answer": answer
    }


# ==========================================
# 3. Out-of-Scope Node
# ==========================================

def out_of_scope_node(state: GraphState) -> dict:

    user_query = state.get("user_query", "")

    if is_arabic(user_query):

        answer = (
            "عذراً، هذا السؤال خارج نطاق LexGuard AI. "
            "النظام متخصص في عقود العمل المصرية "
            "وقانون العمل المصري فقط."
        )

    else:

        answer = (
            "Sorry, this request is outside the scope of LexGuard AI. "
            "The system specializes in Egyptian employment contracts "
            "and Egyptian labor law only."
        )

    return {
        "answer": answer
    }