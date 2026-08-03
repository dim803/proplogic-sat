import itertools
import pytest

from proplogic import parse_formula, resolve, resolution_refutation, is_satisfiable_by_resolution, entails
from proplogic import is_satisfiable_by_table, to_cnf, extract_clauses
from proplogic.formula import Var, Not, And, Or


def test_resolve_finds_complementary_literal():
    c1 = frozenset({("p", True), ("q", True)})
    c2 = frozenset({("p", False), ("r", True)})
    resolvents = resolve(c1, c2)
    assert frozenset({("q", True), ("r", True)}) in resolvents


def test_resolve_no_complementary_literal_gives_no_resolvents():
    c1 = frozenset({("p", True)})
    c2 = frozenset({("q", True)})
    assert resolve(c1, c2) == set()


def test_resolve_excludes_tautological_resolvent():
    # resolving (p | q) and (!p | !q) on p gives (q | !q), a tautology -- excluded
    c1 = frozenset({("p", True), ("q", True)})
    c2 = frozenset({("p", False), ("q", False)})
    resolvents = resolve(c1, c2)
    assert frozenset({("q", True), ("q", False)}) not in resolvents


def test_resolve_two_unit_clauses_to_empty_clause():
    c1 = frozenset({("p", True)})
    c2 = frozenset({("p", False)})
    assert frozenset() in resolve(c1, c2)


def test_unsatisfiable_formula_derives_empty_clause():
    clauses = extract_clauses(to_cnf(parse_formula("p & !p")))
    result = resolution_refutation(clauses)
    assert result.unsatisfiable
    assert any(len(s.resolvent) == 0 for s in result.steps)


def test_satisfiable_formula_saturates_without_empty_clause():
    clauses = extract_clauses(to_cnf(parse_formula("p | q")))
    result = resolution_refutation(clauses)
    assert not result.unsatisfiable


# ---------------------------------------------------------------------- #
# Classic entailment examples
# ---------------------------------------------------------------------- #

def test_modus_ponens_entails():
    result = entails([parse_formula("p"), parse_formula("p -> q")], parse_formula("q"))
    assert result.unsatisfiable  # entailment holds


def test_hypothetical_syllogism_entails():
    result = entails(
        [parse_formula("p -> q"), parse_formula("q -> r")],
        parse_formula("p -> r"),
    )
    assert result.unsatisfiable


def test_modus_tollens_entails():
    result = entails(
        [parse_formula("p -> q"), parse_formula("!q")],
        parse_formula("!p"),
    )
    assert result.unsatisfiable


def test_invalid_entailment_correctly_rejected():
    result = entails([parse_formula("p")], parse_formula("q"))
    assert not result.unsatisfiable  # p does NOT entail q


def test_entailment_with_no_premises_checks_validity():
    # an empty premise list + a tautology as conclusion should entail
    # (equivalent to checking !conclusion is unsatisfiable, i.e. conclusion is valid)
    result = entails([], parse_formula("p | !p"))
    assert result.unsatisfiable


def test_resolution_proof_trace_is_well_formed():
    result = entails([parse_formula("p"), parse_formula("p -> q")], parse_formula("q"))
    assert result.unsatisfiable
    assert len(result.steps) > 0
    # the last step (or some step) should derive the empty clause
    assert any(len(s.resolvent) == 0 for s in result.steps)


# ---------------------------------------------------------------------- #
# Exhaustive cross-validation: resolution-based SAT must agree with
# brute-force truth-table SAT on a broad range of formulas, not just a few
# hand-picked cases -- the same rigor pattern used elsewhere in this series
# (Berlekamp vs. brute-force factoring, group axiom checks, etc).
# ---------------------------------------------------------------------- #

def _all_formulas_up_to_depth(variables, depth):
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


def test_resolution_sat_matches_truth_table_sat_exhaustively():
    variables = ["p", "q", "r"]
    formulas = _all_formulas_up_to_depth(variables, depth=2)
    checked = 0
    mismatches = []
    for f in formulas:
        resolution_result = is_satisfiable_by_resolution(f)
        resolution_sat = not resolution_result.unsatisfiable
        brute_force_sat = is_satisfiable_by_table(f)
        if resolution_sat != brute_force_sat:
            mismatches.append(f)
        checked += 1
    assert mismatches == [], f"resolution disagreed with brute force on: {mismatches}"
    assert checked > 50


def test_resolution_max_steps_guard_raises_cleanly():
    # a deliberately excessive cap of 0 should trigger the guard immediately
    # on any formula requiring at least one resolution step
    clauses = extract_clauses(to_cnf(parse_formula("p & !p")))
    with pytest.raises(RuntimeError):
        resolution_refutation(clauses, max_steps=0)
