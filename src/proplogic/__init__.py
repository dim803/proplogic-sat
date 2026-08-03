"""
proplogic
---------
A propositional logic toolkit: parse formulas, generate truth tables,
convert to CNF, and prove satisfiability/entailment via resolution -- with
a Tkinter GUI (proplogic.gui) on top.
"""

from .formula import Formula, Var, Not, And, Or, Implies, Iff, get_variables
from .parser import parse_formula, ParseError
from .truth_table import (
    evaluate,
    generate_truth_table,
    TruthTable,
    is_tautology,
    is_contradiction,
    is_satisfiable_by_table,
    satisfying_assignments,
)
from .cnf import to_cnf, extract_clauses, clauses_to_string
from .resolution import (
    resolve,
    resolution_refutation,
    is_satisfiable_by_resolution,
    entails,
    ResolutionResult,
    ResolutionStep,
)

__all__ = [
    "Formula", "Var", "Not", "And", "Or", "Implies", "Iff", "get_variables",
    "parse_formula", "ParseError",
    "evaluate", "generate_truth_table", "TruthTable",
    "is_tautology", "is_contradiction", "is_satisfiable_by_table", "satisfying_assignments",
    "to_cnf", "extract_clauses", "clauses_to_string",
    "resolve", "resolution_refutation", "is_satisfiable_by_resolution", "entails",
    "ResolutionResult", "ResolutionStep",
]
