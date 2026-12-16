
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# Load environment variables from .env
load_dotenv()


# ==========================================
# Model Configuration
# ==========================================

ROUTER_MODEL = "openai/gpt-oss-20b"
QA_MODEL = "openai/gpt-oss-120b"


# ==========================================
# LLM Factory
# ==========================================

def get_llm(
    model: str = ROUTER_MODEL,
    temperature: float = 0
):
    return ChatGroq(
        model=model,
        temperature=temperature
    )


# ==========================================
# Specialized Model Access
# ==========================================

def get_router_llm():
    return get_llm(model=ROUTER_MODEL)


def get_qa_llm():
    return get_llm(model=QA_MODEL)
