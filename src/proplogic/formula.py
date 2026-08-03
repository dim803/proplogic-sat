"""
formula.py
----------
The AST for propositional logic formulas: Var, Not, And, Or, Implies, Iff.
Each node is hashable and comparable by structure, so formulas can be used
as dict keys / set members (used by the CNF and resolution machinery).
"""

from __future__ import annotations
from dataclasses import dataclass


class Formula:
    """Base class. Subclasses implement __repr__ for pretty-printing."""


@dataclass(frozen=True)
class Var(Formula):
    name: str

    def __repr__(self):
        return self.name


@dataclass(frozen=True)
class Not(Formula):
    operand: Formula

    def __repr__(self):
        inner = repr(self.operand)
        if isinstance(self.operand, (Var,)):
            return f"\u00ac{inner}"
        return f"\u00ac({inner})"


@dataclass(frozen=True)
class And(Formula):
    left: Formula
    right: Formula

    def __repr__(self):
        return f"({self.left!r} \u2227 {self.right!r})"


@dataclass(frozen=True)
class Or(Formula):
    left: Formula
    right: Formula

    def __repr__(self):
        return f"({self.left!r} \u2228 {self.right!r})"


@dataclass(frozen=True)
class Implies(Formula):
    left: Formula
    right: Formula

    def __repr__(self):
        return f"({self.left!r} \u2192 {self.right!r})"


@dataclass(frozen=True)
class Iff(Formula):
    left: Formula
    right: Formula

    def __repr__(self):
        return f"({self.left!r} \u2194 {self.right!r})"


def get_variables(formula: Formula) -> list:
    """All variable names appearing in `formula`, sorted alphabetically."""
    names = set()

    def visit(f):
        if isinstance(f, Var):
            names.add(f.name)
        elif isinstance(f, Not):
            visit(f.operand)
        elif isinstance(f, (And, Or, Implies, Iff)):
            visit(f.left)
            visit(f.right)
        else:
            raise TypeError(f"unknown formula node: {f!r}")

    visit(formula)
    return sorted(names)
