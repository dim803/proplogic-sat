"""
truth_table.py
---------------
Evaluates a formula under a variable assignment, and generates the full
truth table (all 2^n assignments) for its variables.
"""

from __future__ import annotations
from dataclasses import dataclass
from itertools import product

from .formula import Formula, Var, Not, And, Or, Implies, Iff, get_variables


def evaluate(formula: Formula, assignment: dict) -> bool:
    """assignment: dict mapping variable name -> bool."""
    if isinstance(formula, Var):
        if formula.name not in assignment:
            raise KeyError(f"no truth value assigned to variable {formula.name!r}")
        return assignment[formula.name]
    if isinstance(formula, Not):
        return not evaluate(formula.operand, assignment)
    if isinstance(formula, And):
        return evaluate(formula.left, assignment) and evaluate(formula.right, assignment)
    if isinstance(formula, Or):
        return evaluate(formula.left, assignment) or evaluate(formula.right, assignment)
    if isinstance(formula, Implies):
        return (not evaluate(formula.left, assignment)) or evaluate(formula.right, assignment)
    if isinstance(formula, Iff):
        return evaluate(formula.left, assignment) == evaluate(formula.right, assignment)
    raise TypeError(f"unknown formula node: {formula!r}")


@dataclass
class TruthTable:
    variables: list
    rows: list  # list of (assignment_tuple, result_bool), assignment_tuple aligned to variables

    def summary(self) -> str:
        header = " | ".join(self.variables) + " | result"
        lines = [header, "-" * len(header)]
        for values, result in self.rows:
            lines.append(" | ".join("T" if v else "F" for v in values) + " | " + ("T" if result else "F"))
        return "\n".join(lines)


def generate_truth_table(formula: Formula) -> TruthTable:
    variables = get_variables(formula)
    rows = []
    for combo in product([False, True], repeat=len(variables)):
        assignment = dict(zip(variables, combo))
        result = evaluate(formula, assignment)
        rows.append((combo, result))
    return TruthTable(variables=variables, rows=rows)


def is_tautology(formula: Formula) -> bool:
    table = generate_truth_table(formula)
    return all(result for _, result in table.rows)


def is_contradiction(formula: Formula) -> bool:
    table = generate_truth_table(formula)
    return all(not result for _, result in table.rows)


def is_satisfiable_by_table(formula: Formula) -> bool:
    """Brute-force satisfiability via the full truth table -- used both
    directly and as a cross-check against the resolution-based prover."""
    table = generate_truth_table(formula)
    return any(result for _, result in table.rows)


def satisfying_assignments(formula: Formula) -> list:
    table = generate_truth_table(formula)
    return [dict(zip(table.variables, values)) for values, result in table.rows if result]
