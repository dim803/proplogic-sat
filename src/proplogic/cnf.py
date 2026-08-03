"""
cnf.py
------
Converts a formula to Conjunctive Normal Form via the standard three-step
textbook algorithm:

  1. eliminate_biconditionals: a<->b  becomes  (a->b) & (b->a)
  2. eliminate_implications:   a->b   becomes  !a | b
  3. push_negations (to NNF):  De Morgan's laws and double-negation elimination,
                                so every NOT is applied directly to a variable
  4. distribute_or_over_and:   a | (b & c)  becomes  (a | b) & (a | c),
                                applied recursively until no OR has an AND
                                as either argument

Also provides extract_clauses, which flattens a CNF-form Formula tree into
the clause-set representation (a frozenset of frozensets of literals) that
resolution.py operates on. A literal is a (name, is_positive) pair.
"""

from __future__ import annotations

from .formula import Formula, Var, Not, And, Or, Implies, Iff


def eliminate_biconditionals(f: Formula) -> Formula:
    if isinstance(f, Var):
        return f
    if isinstance(f, Not):
        return Not(eliminate_biconditionals(f.operand))
    if isinstance(f, And):
        return And(eliminate_biconditionals(f.left), eliminate_biconditionals(f.right))
    if isinstance(f, Or):
        return Or(eliminate_biconditionals(f.left), eliminate_biconditionals(f.right))
    if isinstance(f, Implies):
        return Implies(eliminate_biconditionals(f.left), eliminate_biconditionals(f.right))
    if isinstance(f, Iff):
        left = eliminate_biconditionals(f.left)
        right = eliminate_biconditionals(f.right)
        return And(Implies(left, right), Implies(right, left))
    raise TypeError(f"unknown formula node: {f!r}")


def eliminate_implications(f: Formula) -> Formula:
    if isinstance(f, Var):
        return f
    if isinstance(f, Not):
        return Not(eliminate_implications(f.operand))
    if isinstance(f, And):
        return And(eliminate_implications(f.left), eliminate_implications(f.right))
    if isinstance(f, Or):
        return Or(eliminate_implications(f.left), eliminate_implications(f.right))
    if isinstance(f, Implies):
        return Or(Not(eliminate_implications(f.left)), eliminate_implications(f.right))
    if isinstance(f, Iff):
        raise ValueError("call eliminate_biconditionals before eliminate_implications")
    raise TypeError(f"unknown formula node: {f!r}")


def push_negations(f: Formula) -> Formula:
    """Converts to negation normal form: NOT applied only to variables."""
    if isinstance(f, Var):
        return f
    if isinstance(f, And):
        return And(push_negations(f.left), push_negations(f.right))
    if isinstance(f, Or):
        return Or(push_negations(f.left), push_negations(f.right))
    if isinstance(f, Not):
        inner = f.operand
        if isinstance(inner, Var):
            return f
        if isinstance(inner, Not):
            return push_negations(inner.operand)  # double negation
        if isinstance(inner, And):
            return Or(push_negations(Not(inner.left)), push_negations(Not(inner.right)))
        if isinstance(inner, Or):
            return And(push_negations(Not(inner.left)), push_negations(Not(inner.right)))
        raise ValueError("push_negations requires implications/biconditionals already eliminated")
    if isinstance(f, (Implies, Iff)):
        raise ValueError("push_negations requires implications/biconditionals already eliminated")
    raise TypeError(f"unknown formula node: {f!r}")


def distribute_or_over_and(f: Formula) -> Formula:
    if isinstance(f, Var):
        return f
    if isinstance(f, Not):
        return f  # NNF guarantees NOT is only ever applied to a Var by this point
    if isinstance(f, And):
        return And(distribute_or_over_and(f.left), distribute_or_over_and(f.right))
    if isinstance(f, Or):
        left = distribute_or_over_and(f.left)
        right = distribute_or_over_and(f.right)
        if isinstance(left, And):
            return And(
                distribute_or_over_and(Or(left.left, right)),
                distribute_or_over_and(Or(left.right, right)),
            )
        if isinstance(right, And):
            return And(
                distribute_or_over_and(Or(left, right.left)),
                distribute_or_over_and(Or(left, right.right)),
            )
        return Or(left, right)
    raise TypeError(f"unknown formula node: {f!r}")


def to_cnf(f: Formula) -> Formula:
    """Full pipeline: eliminate <->, eliminate ->, push negations, distribute."""
    f = eliminate_biconditionals(f)
    f = eliminate_implications(f)
    f = push_negations(f)
    f = distribute_or_over_and(f)
    return f


def extract_clauses(cnf_formula: Formula) -> frozenset:
    """
    Flattens a CNF-form Formula (an AND of ORs of literals, or something
    simpler, e.g. a single clause or a single literal) into a clause set:
    frozenset of frozenset of (name, is_positive) literal pairs.
    """
    def clause_of(f) -> frozenset:
        if isinstance(f, Var):
            return frozenset({(f.name, True)})
        if isinstance(f, Not) and isinstance(f.operand, Var):
            return frozenset({(f.operand.name, False)})
        if isinstance(f, Or):
            return clause_of(f.left) | clause_of(f.right)
        raise ValueError(f"not a valid clause (formula not in CNF?): {f!r}")

    def collect_clauses(f):
        if isinstance(f, And):
            return collect_clauses(f.left) | collect_clauses(f.right)
        return {clause_of(f)}

    return frozenset(collect_clauses(cnf_formula))


def clauses_to_string(clauses: frozenset) -> str:
    def lit_str(lit):
        name, positive = lit
        return name if positive else f"\u00ac{name}"

    def clause_str(clause):
        if not clause:
            return "\u25a1"  # empty clause (contradiction), displayed as a hollow square
        return "(" + " \u2228 ".join(sorted(lit_str(l) for l in clause)) + ")"

    return " \u2227 ".join(sorted(clause_str(c) for c in clauses))
