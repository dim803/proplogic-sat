import pytest

from proplogic import (
    parse_formula,
    evaluate,
    generate_truth_table,
    is_tautology,
    is_contradiction,
    is_satisfiable_by_table,
    satisfying_assignments,
)


def test_evaluate_basic_operators():
    assert evaluate(parse_formula("p & q"), {"p": True, "q": True}) is True
    assert evaluate(parse_formula("p & q"), {"p": True, "q": False}) is False
    assert evaluate(parse_formula("p | q"), {"p": False, "q": True}) is True
    assert evaluate(parse_formula("!p"), {"p": True}) is False
    assert evaluate(parse_formula("p -> q"), {"p": True, "q": False}) is False
    assert evaluate(parse_formula("p -> q"), {"p": False, "q": False}) is True
    assert evaluate(parse_formula("p <-> q"), {"p": True, "q": True}) is True
    assert evaluate(parse_formula("p <-> q"), {"p": True, "q": False}) is False


def test_evaluate_missing_variable_raises():
    with pytest.raises(KeyError):
        evaluate(parse_formula("p & q"), {"p": True})


def test_truth_table_row_count_is_2_to_the_n():
    f = parse_formula("p & q & r")
    table = generate_truth_table(f)
    assert len(table.rows) == 8
    assert table.variables == ["p", "q", "r"]


def test_truth_table_of_implication_matches_definition():
    table = generate_truth_table(parse_formula("p -> q"))
    results = dict(zip(
        [tuple(v) for v, _ in table.rows],
        [r for _, r in table.rows],
    ))
    assert results[(False, False)] is True
    assert results[(False, True)] is True
    assert results[(True, False)] is False
    assert results[(True, True)] is True


# ---------------------------------------------------------------------- #
# Classic logical laws, checked as tautologies
# ---------------------------------------------------------------------- #

@pytest.mark.parametrize("law", [
    "p | !p",                          # law of excluded middle
    "!(p & !p)",                       # law of non-contradiction
    "(p -> q) <-> (!p | q)",           # material implication
    "!(p & q) <-> (!p | !q)",          # De Morgan's
    "!(p | q) <-> (!p & !q)",          # De Morgan's
    "(p -> q) <-> (!q -> !p)",         # contrapositive
    "((p -> q) & (q -> r)) -> (p -> r)",  # hypothetical syllogism
    "((p -> q) & p) -> q",             # modus ponens
    "((p -> q) & !q) -> !p",           # modus tollens
    "p <-> !!p",                       # double negation
])
def test_classic_tautologies(law):
    assert is_tautology(parse_formula(law)), f"expected a tautology: {law}"


def test_contradiction():
    assert is_contradiction(parse_formula("p & !p"))
    assert not is_contradiction(parse_formula("p | !p"))


def test_satisfiable_and_satisfying_assignments():
    f = parse_formula("p & !q")
    assert is_satisfiable_by_table(f)
    models = satisfying_assignments(f)
    assert models == [{"p": True, "q": False}]


def test_unsatisfiable_has_no_models():
    f = parse_formula("p & !p")
    assert not is_satisfiable_by_table(f)
    assert satisfying_assignments(f) == []
