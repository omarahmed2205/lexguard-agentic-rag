
from src.graph.prompts import LEGAL_QA_PROMPT

prompt = LEGAL_QA_PROMPT.invoke({
    "user_query": "What is the maximum probation period?",
    "context": "Article 90: The probation period shall not exceed three months."
})

print(prompt.to_string())
print("\nLegal Q&A Prompt initialized successfully!")
