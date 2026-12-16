
from src.graph.llm import get_router_llm, get_qa_llm

router_llm = get_router_llm()
qa_llm = get_qa_llm()

print("Router Model:", router_llm.model_name)
print("QA Model:", qa_llm.model_name)

print("\nLLM configuration loaded successfully!")
