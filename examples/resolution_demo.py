"""
resolution_demo.py
----------------------
Runs the resolution prover on satisfiability checks and classic entailment
arguments, printing the full proof trace.
"""

from proplogic import parse_formula, resolution_refutation, entails, to_cnf, extract_clauses, clauses_to_string


def print_trace(result):
    print(f"  {'UNSATISFIABLE' if result.unsatisfiable else 'SATISFIABLE'}  "
          f"({len(result.steps)} resolution step(s))")
    for step in result.steps:
        print(f"    {clauses_to_string(frozenset({step.clause1}))}  +  "
              f"{clauses_to_string(frozenset({step.clause2}))}  ->  "
              f"{clauses_to_string(frozenset({step.resolvent}))}")


if __name__ == "__main__":
    print("=== Satisfiability checks ===\n")
    for text in ["p & !p", "p | q", "(p|q) & (!p|q) & (p|!q) & (!p|!q)"]:
        print(f"{text}:")
        clauses = extract_clauses(to_cnf(parse_formula(text)))
        print_trace(resolution_refutation(clauses))
        print()

    print("=== Entailment: classic arguments ===\n")

    print("Modus ponens: p, p->q |= q")
    result = entails([parse_formula("p"), parse_formula("p -> q")], parse_formula("q"))
    print_trace(result)
    print()

    print("Hypothetical syllogism: p->q, q->r |= p->r")
    result = entails([parse_formula("p -> q"), parse_formula("q -> r")], parse_formula("p -> r"))
    print_trace(result)
    print()

    print("A concrete example: rain->wet, rain |= wet")
    result = entails([parse_formula("rain -> wet"), parse_formula("rain")], parse_formula("wet"))
    print_trace(result)
    print()

    print("An INVALID argument: p |= q  (should NOT entail)")
    result = entails([parse_formula("p")], parse_formula("q"))
    print_trace(result)
