
from src.graph.prompts import INTENT_ROUTER_PROMPT

prompt_value = INTENT_ROUTER_PROMPT.invoke({
    "user_query": "What is the probation period?"
})

print("=" * 50)
print("LEXGUARD AI - INTENT ROUTER PROMPT TEST")
print("=" * 50)

for message in prompt_value.messages:
    print(f"\n{message.type.upper()}:")
    print(message.content)

print("\nPrompt initialized successfully!")
