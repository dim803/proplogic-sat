"""
parser.py
---------
Recursive-descent parser for propositional logic, by standard precedence
(loosest to tightest binding): <-> , -> , | (or), & (and), ! (not), atoms.

Both symbolic and ASCII operator spellings are accepted, so formulas can be
typed on a normal keyboard:

    NOT: !  ~  \u00ac
    AND: &  \u2227   (also the word 'and', case-insensitive)
    OR:  |  \u2228   (also the word 'or')
    IMPLIES: ->  \u2192
    IFF: <->  \u2194

Grammar (recursive descent, one function per precedence level):

    iff     := implies ( '<->' implies )*
    implies := or ( '->' or )?          (right-associative: a->b->c = a->(b->c))
    or      := and ( '|' and )*
    and     := not ( '&' not )*
    not     := '!' not | atom
    atom    := VAR | '(' iff ')'
"""

from __future__ import annotations
import re

from .formula import Formula, Var, Not, And, Or, Implies, Iff


class ParseError(ValueError):
    """Raised on malformed input, with the offending position when known."""


_TOKEN_SPEC = [
    ("IFF", r"<->|\u2194"),
    ("IMPLIES", r"->|\u2192"),
    ("AND", r"&|\u2227|\bAND\b|\band\b"),
    ("OR", r"\||\u2228|\bOR\b|\bor\b"),
    ("NOT", r"!|~|\u00ac|\bNOT\b|\bnot\b"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("VAR", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("SKIP", r"\s+"),
]
_TOKEN_RE = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in _TOKEN_SPEC))

_RESERVED = {"AND", "OR", "NOT"}


def tokenize(text: str):
    tokens = []
    pos = 0
    while pos < len(text):
        m = _TOKEN_RE.match(text, pos)
        if not m:
            raise ParseError(f"unexpected character {text[pos]!r} at position {pos}")
        kind = m.lastgroup
        value = m.group()
        pos = m.end()
        if kind == "SKIP":
            continue
        if kind == "VAR" and value.upper() in _RESERVED:
            # a bare reserved word matched as VAR only if not already caught
            # by the AND/OR/NOT patterns above (word-boundary regex) -- this
            # branch is defensive and should not normally trigger.
            kind = value.upper()
        tokens.append((kind, value, m.start()))
    tokens.append(("EOF", "", len(text)))
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def expect(self, kind):
        tok = self.peek()
        if tok[0] != kind:
            raise ParseError(f"expected {kind} but found {tok[1]!r} at position {tok[2]}")
        return self.advance()

    def parse(self) -> Formula:
        formula = self.parse_iff()
        self.expect("EOF")
        return formula

    def parse_iff(self) -> Formula:
        left = self.parse_implies()
        while self.peek()[0] == "IFF":
            self.advance()
            right = self.parse_implies()
            left = Iff(left, right)
        return left

    def parse_implies(self) -> Formula:
        left = self.parse_or()
        if self.peek()[0] == "IMPLIES":
            self.advance()
            right = self.parse_implies()  # right-associative
            return Implies(left, right)
        return left

    def parse_or(self) -> Formula:
        left = self.parse_and()
        while self.peek()[0] == "OR":
            self.advance()
            right = self.parse_and()
            left = Or(left, right)
        return left

    def parse_and(self) -> Formula:
        left = self.parse_not()
        while self.peek()[0] == "AND":
            self.advance()
            right = self.parse_not()
            left = And(left, right)
        return left

    def parse_not(self) -> Formula:
        if self.peek()[0] == "NOT":
            self.advance()
            operand = self.parse_not()
            return Not(operand)
        return self.parse_atom()

    def parse_atom(self) -> Formula:
        tok = self.peek()
        if tok[0] == "VAR":
            self.advance()
            return Var(tok[1])
        if tok[0] == "LPAREN":
            self.advance()
            inner = self.parse_iff()
            self.expect("RPAREN")
            return inner
        raise ParseError(f"expected a variable or '(' but found {tok[1]!r} at position {tok[2]}")


def parse_formula(text: str) -> Formula:
    if not text or not text.strip():
        raise ParseError("empty formula")
    tokens = tokenize(text)
    return _Parser(tokens).parse()
