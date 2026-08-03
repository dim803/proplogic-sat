import itertools
import pytest

from proplogic import parse_formula, to_cnf, extract_clauses, clauses_to_string
from proplogic.formula import Iff, Or, And, Not, Var
from proplogic.truth_table import is_tautology


def test_cnf_of_implication():
    cnf = to_cnf(parse_formula("p -> q"))
    assert cnf == Or(Not(Var("p")), Var("q"))


def test_cnf_of_biconditional():
    cnf = to_cnf(parse_formula("p <-> q"))
    clauses = extract_clauses(cnf)
    # (!p|q) & (!q|p)
    assert frozenset({("p", False), ("q", True)}) in clauses
    assert frozenset({("q", False), ("p", True)}) in clauses
    assert len(clauses) == 2


def test_de_morgan_via_cnf():
    cnf = to_cnf(parse_formula("!(p & q)"))
    assert cnf == Or(Not(Var("p")), Not(Var("q")))


def test_extract_clauses_of_single_variable():
    clauses = extract_clauses(to_cnf(parse_formula("p")))
    assert clauses == frozenset({frozenset({("p", True)})})


def test_extract_clauses_rejects_non_cnf_input():
    with pytest.raises(ValueError):
        extract_clauses(parse_formula("p -> q"))  # not yet converted


def test_clauses_to_string_readable():
    clauses = extract_clauses(to_cnf(parse_formula("p -> q")))
    s = clauses_to_string(clauses)
    assert "p" in s and "q" in s


# ---------------------------------------------------------------------- #
# The real correctness check: CNF must be logically EQUIVALENT to the
# original formula, verified exhaustively via truth tables, not just on a
# handful of hand-picked examples.
# ---------------------------------------------------------------------- #

def _all_formulas_up_to_depth(variables, depth):
    """Generates a broad range of formulas over `variables` up to a given
    AST depth, for exhaustive equivalence testing."""
    if depth == 0:
        return [Var(v) for v in variables]
    smaller = _all_formulas_up_to_depth(variables, depth - 1)
    formulas = list(smaller)
    for f in smaller:
        formulas.append(Not(f))
    for f1, f2 in itertools.product(smaller, repeat=2):
        formulas.append(And(f1, f2))
        formulas.append(Or(f1, f2))
    return formulas


def test_cnf_is_logically_equivalent_to_original_exhaustively():
    from proplogic.formula import Implies
    variables = ["p", "q", "r"]
    formulas = _all_formulas_up_to_depth(variables, depth=2)
    checked = 0
    for f in formulas:
        cnf = to_cnf(f)
        equivalence = Iff(f, cnf)
        assert is_tautology(equivalence), f"CNF not equivalent to original for {f!r}"
        checked += 1
    assert checked > 50  # sanity check the loop covered a meaningful range


def test_cnf_with_implications_and_biconditionals_equivalent():
    from proplogic.formula import Implies
    tests = [
        Implies(Var("p"), Var("q")),
        Iff(Var("p"), Var("q")),
        Implies(And(Var("p"), Var("q")), Var("r")),
        Iff(Implies(Var("p"), Var("q")), Var("r")),
        Not(Implies(Var("p"), Var("q"))),
    ]
    for f in tests:
        cnf = to_cnf(f)
        assert is_tautology(Iff(f, cnf)), f"not equivalent: {f!r}"
