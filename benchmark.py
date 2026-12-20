import json
import time
from uuid import uuid4
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from src.graph.workflow import build_workflow


CASES = [
    {
        "name": "Probation Question",
        "query": "What is the maximum probation period?",
        "contract": "",
        "intent": "legal_qa",
        "articles": ["90"]
    },
    {
        "name": "Annual Leave Question",
        "query": "What are the annual leave rights?",
        "contract": "",
        "intent": "legal_qa",
        "articles": ["124", "125"]
    },
    {
        "name": "Working Hours Question",
        "query": "What are the rules for overtime and rest breaks?",
        "contract": "",
        "intent": "legal_qa",
        "articles": ["118", "121"]
    },
    {
        "name": "Risky Probation Clause",
        "query": "Audit this employment contract",
        "contract": (
            "## Probation Period\n\n"
            "The employee shall undergo a probation "
            "period of twelve months."
        ),
        "intent": "contract_audit",
        "articles": ["90"],
        "risk": "high"
    },
    {
        "name": "Risky Annual Leave Clause",
        "query": "Audit this employment contract",
        "contract": (
            "## Annual Leave\n\n"
            "The employee is not entitled to any annual leave."
        ),
        "intent": "contract_audit",
        "articles": ["124", "125"],
        "risk": "high"
    },
    {
        "name": "General Greeting",
        "query": "Hello",
        "contract": "",
        "intent": "general",
        "articles": []
    },
    {
        "name": "Out of Scope",
        "query": "What is the capital of Japan?",
        "contract": "",
        "intent": "out_of_scope",
        "articles": []
    }
]


graph = build_workflow()
results = []


for case in CASES:

    print("\n" + "=" * 60)
    print(case["name"])

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 50
    }

    start = time.perf_counter()

    graph.invoke(
        {
            "user_query": case["query"],
            "contract_text": case["contract"]
        },
        config=config
    )

    elapsed = time.perf_counter() - start

    state = graph.get_state(config).values

    docs = state.get("retrieved_docs", [])
    findings = state.get("findings", [])

    articles = sorted({
        str(doc.metadata.get("article_number"))
        for doc in docs
        if doc.metadata.get("article_number") is not None
    })

    expected = set(case["articles"])
    matched = expected.intersection(articles)

    result = {
        "case": case["name"],
        "expected_intent": case["intent"],
        "actual_intent": state.get("intent"),
        "intent_correct": state.get("intent") == case["intent"],
        "retrieved_articles": articles,
        "retrieval_hit": bool(matched) if expected else None,
        "latency_seconds": round(elapsed, 2),
        "retry_count": state.get("retry_count", 0),
        "evaluation": state.get("evaluation_feedback"),
        "answer": state.get("answer", ""),
        "findings": findings,
        "evidence": [
            {
                "metadata": doc.metadata,
                "text": doc.page_content
            }
            for doc in docs
        ]
    }

    if "risk" in case:

        result["risk_detected"] = any(
            finding.get("risk_level") == case["risk"]
            for finding in findings
        )

    results.append(result)

    for key in [
        "actual_intent",
        "intent_correct",
        "retrieved_articles",
        "retrieval_hit",
        "latency_seconds",
        "retry_count",
        "risk_detected"
    ]:
        if key in result:
            print(f"{key}: {result[key]}")


Path("evaluation").mkdir(exist_ok=True)

Path("evaluation/benchmark_results.json").write_text(
    json.dumps(
        results,
        indent=2,
        ensure_ascii=False,
        default=str
    ),
    encoding="utf-8"
)

print("\nBENCHMARK COMPLETED!")
print("Results: evaluation/benchmark_results.json")