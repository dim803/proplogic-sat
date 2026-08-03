"""
cnf_demo.py
--------------
Converts several formulas to CNF and verifies logical equivalence via truth
table against the original.
"""

from proplogic import parse_formula, to_cnf, extract_clauses, clauses_to_string, is_tautology
from proplogic.formula import Iff


if __name__ == "__main__":
    formulas = [
        "p -> q",
        "p <-> q",
        "!(p & q)",
        "!(p | q)",
        "p -> (q -> r)",
        "(p <-> q) & r",
    ]
    for text in formulas:
        f = parse_formula(text)
        cnf = to_cnf(f)
        clauses = extract_clauses(cnf)
        equivalent = is_tautology(Iff(f, cnf))
        print(f"{text}")
        print(f"  CNF: {cnf!r}")
        print(f"  clauses: {clauses_to_string(clauses)}")
        print(f"  verified equivalent to original: {equivalent}")
        print()
