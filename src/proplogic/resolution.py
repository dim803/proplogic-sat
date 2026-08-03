"""
resolution.py
--------------
Resolution refutation: given a set of clauses, repeatedly resolve pairs of
clauses on complementary literals, adding the resolvents, until either the
empty clause is derived (the clause set is UNSATISFIABLE) or no new
resolvents are produced (the clause set is SATISFIABLE -- resolution is
refutation-complete for propositional logic, so saturating without deriving
the empty clause proves satisfiability, not just "we gave up").

Used for entailment: to check whether premises P1, ..., Pn entail a
conclusion Q, negate the conclusion and check whether P1 & ... & Pn & !Q is
unsatisfiable (the standard "proof by refutation" reduction).
"""

from __future__ import annotations
from dataclasses import dataclass

from .formula import Formula, Not, And
from .cnf import to_cnf, extract_clauses


def resolve(clause1: frozenset, clause2: frozenset):
    """
    All resolvents of clause1 and clause2 (there can be more than one
    complementary literal pair). Tautological resolvents (containing both
    p and !p) are excluded -- a standard optimization that does not affect
    completeness of the refutation procedure.
    """
    resolvents = set()
    for lit in clause1:
        name, positive = lit
        complement = (name, not positive)
        if complement in clause2:
            resolvent = (clause1 - {lit}) | (clause2 - {complement})
            if not _is_tautological(resolvent):
                resolvents.add(frozenset(resolvent))
    return resolvents


def _is_tautological(clause) -> bool:
    names_positive = {name for name, positive in clause if positive}
    names_negative = {name for name, positive in clause if not positive}
    return bool(names_positive & names_negative)


@dataclass
class ResolutionStep:
    clause1: frozenset
    clause2: frozenset
    resolvent: frozenset


@dataclass
class ResolutionResult:
    unsatisfiable: bool
    steps: list  # list of ResolutionStep, in the order resolvents were derived
    final_clauses: frozenset


def resolution_refutation(clauses, max_steps: int = 20000) -> ResolutionResult:
    """
    The classic given-clause resolution loop. max_steps guards against
    runaway blowup on larger inputs -- this is a "lite" prover for small
    formulas, not an industrial SAT solver, and says so honestly if it hits
    the cap rather than silently returning a wrong answer.
    """
    clauses = set(clauses)
    steps = []
    step_count = 0

    while True:
        clause_list = list(clauses)
        new_resolvents = set()
        for i in range(len(clause_list)):
            for j in range(i + 1, len(clause_list)):
                c1, c2 = clause_list[i], clause_list[j]
                for resolvent in resolve(c1, c2):
                    step_count += 1
                    if step_count > max_steps:
                        raise RuntimeError(
                            f"resolution exceeded {max_steps} steps without terminating; "
                            "this formula is too large for this 'lite' prover"
                        )
                    if resolvent not in clauses and resolvent not in new_resolvents:
                        steps.append(ResolutionStep(c1, c2, resolvent))
                        new_resolvents.add(resolvent)
                        if not resolvent:  # empty clause: contradiction derived
                            return ResolutionResult(
                                unsatisfiable=True, steps=steps,
                                final_clauses=frozenset(clauses | new_resolvents),
                            )
        if new_resolvents <= clauses:
            return ResolutionResult(unsatisfiable=False, steps=steps, final_clauses=frozenset(clauses))
        clauses |= new_resolvents


def is_satisfiable_by_resolution(formula: Formula) -> ResolutionResult:
    clauses = extract_clauses(to_cnf(formula))
    return resolution_refutation(clauses)


def entails(premises: list, conclusion: Formula) -> ResolutionResult:
    """
    Whether premises[0] & premises[1] & ... & premises[-1] entails
    conclusion, checked by refutation: negate the conclusion, conjoin with
    the premises, and check unsatisfiability. result.unsatisfiable == True
    means entailment HOLDS.
    """
    combined = Not(conclusion)
    for p in premises:
        combined = And(p, combined)
    clauses = extract_clauses(to_cnf(combined))
    return resolution_refutation(clauses)
