"""
truth_table_demo.py
----------------------
Generates truth tables for several formulas and checks classic logical laws.
"""

from proplogic import parse_formula, generate_truth_table, is_tautology, is_contradiction


if __name__ == "__main__":
    formulas = [
        "p -> q",
        "p | !p",
        "p & !p",
        "(p -> q) <-> (!p | q)",
        "!(p & q) <-> (!p | !q)",
    ]
    for text in formulas:
        f = parse_formula(text)
        table = generate_truth_table(f)
        print(f"Formula: {text}")
        print(table.summary())
        tags = []
        if is_tautology(f):
            tags.append("TAUTOLOGY")
        if is_contradiction(f):
            tags.append("CONTRADICTION")
        if tags:
            print("  ->", ", ".join(tags))
        print()
