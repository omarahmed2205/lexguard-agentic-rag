
from src.graph.audit_nodes import clause_extractor_node


test_contracts = {
    "Markdown Contract": """
## Salary
The monthly salary is 10000 EGP.

## Working Hours
The employee works 8 hours per day.
""",

    "Numbered Contract": """
1. The monthly salary is 10000 EGP.
2. The employee works 8 hours per day.
3. The contract duration is one year.
""",

    "Arabic Contract": """
المادة الأولى: الراتب الشهري 10000 جنيه.
المادة الثانية: ساعات العمل 8 ساعات يوميا.
المادة الثالثة: مدة العقد سنة واحدة.
""",

    "Plain Text Contract": """
The employee receives a monthly salary of 10000 EGP.

The contract duration is one year.
""",

    "Empty Contract": "",
}


expected_counts = {
    "Markdown Contract": 2,
    "Numbered Contract": 3,
    "Arabic Contract": 3,
    "Plain Text Contract": 2,
    "Empty Contract": 0,
}


for name, contract in test_contracts.items():

    state = {"contract_text": contract}

    result = clause_extractor_node(state)
    clauses = result["clauses"]

    print("\n" + "=" * 50)
    print(name)
    print(f"Extracted clauses: {len(clauses)}")

    for clause in clauses:
        print(clause)

    assert len(clauses) == expected_counts[name]
    assert all(clause["text"] in contract for clause in clauses)

    print("TEST PASSED")


print("\nALL TESTS PASSED!")
