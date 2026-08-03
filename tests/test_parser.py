import pytest

from proplogic import parse_formula, ParseError, get_variables
from proplogic.formula import Var, Not, And, Or, Implies, Iff


def test_parses_variable():
    assert parse_formula("p") == Var("p")


def test_operator_precedence_and_binds_tighter_than_or():
    # p | q & r  should parse as  p | (q & r)
    f = parse_formula("p | q & r")
    assert f == Or(Var("p"), And(Var("q"), Var("r")))


def test_implies_binds_looser_than_and_or():
    f = parse_formula("p & q -> r")
    assert f == Implies(And(Var("p"), Var("q")), Var("r"))


def test_iff_binds_loosest():
    f = parse_formula("p -> q <-> r")
    assert f == Iff(Implies(Var("p"), Var("q")), Var("r"))


def test_implies_is_right_associative():
    f = parse_formula("p -> q -> r")
    assert f == Implies(Var("p"), Implies(Var("q"), Var("r")))


def test_not_binds_tightest():
    f = parse_formula("!p & q")
    assert f == And(Not(Var("p")), Var("q"))


def test_double_negation_parses_as_nested_not():
    f = parse_formula("!!p")
    assert f == Not(Not(Var("p")))


def test_parentheses_override_precedence():
    f = parse_formula("(p | q) & r")
    assert f == And(Or(Var("p"), Var("q")), Var("r"))


def test_word_operators_accepted():
    assert parse_formula("p AND q") == And(Var("p"), Var("q"))
    assert parse_formula("p OR q") == Or(Var("p"), Var("q"))
    assert parse_formula("NOT p") == Not(Var("p"))
    assert parse_formula("p and q or NOT r") == parse_formula("p & q | !r")


def test_unicode_operators_accepted():
    assert parse_formula("p \u2227 q") == And(Var("p"), Var("q"))
    assert parse_formula("p \u2228 q") == Or(Var("p"), Var("q"))
    assert parse_formula("\u00acp") == Not(Var("p"))
    assert parse_formula("p \u2192 q") == Implies(Var("p"), Var("q"))
    assert parse_formula("p \u2194 q") == Iff(Var("p"), Var("q"))


def test_get_variables_sorted_and_deduplicated():
    f = parse_formula("q & p & q & r & p")
    assert get_variables(f) == ["p", "q", "r"]


def test_multi_character_variable_names():
    f = parse_formula("rain -> wet_ground")
    assert f == Implies(Var("rain"), Var("wet_ground"))


def test_empty_formula_raises():
    with pytest.raises(ParseError):
        parse_formula("")
    with pytest.raises(ParseError):
        parse_formula("   ")


def test_unmatched_paren_raises():
    with pytest.raises(ParseError):
        parse_formula("(p & q")
    with pytest.raises(ParseError):
        parse_formula("p & q)")


def test_missing_operand_raises():
    with pytest.raises(ParseError):
        parse_formula("p &")
    with pytest.raises(ParseError):
        parse_formula("& p")


def test_consecutive_operators_raise():
    with pytest.raises(ParseError):
        parse_formula("p & & q")


def test_unknown_character_raises():
    with pytest.raises(ParseError):
        parse_formula("p @ q")
