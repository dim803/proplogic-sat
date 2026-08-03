# Propositional Logic SAT-lite

A propositional logic toolkit — parser, truth table generator, CNF conversion, and a
resolution-based satisfiability/entailment prover — with a Tkinter GUI on top. Every proof
the resolution engine produces is fully inspectable: every step names the two clauses
resolved and the resolvent derived, down to the empty clause that proves unsatisfiability.

## Installation

```bash
cd proplogic-sat
pip install -e .
pytest tests/        # 65 tests (GUI tests need a display; see below)
```

On Linux, Tkinter is a separate system package from Python itself:
```bash
sudo apt install python3-tk    # Debian/Ubuntu
```
On Windows and macOS, the standard Python installer already includes Tkinter — no extra
step needed.

### Running the GUI

```bash
proplogic-gui              # installed console script
# or
python -m proplogic.gui
```

### Running the GUI tests

The 9 GUI tests construct real Tkinter widgets, so they need a display. They're **skipped
automatically** (not failed) if none is available:
```bash
pytest tests/                    # GUI tests skip cleanly on a headless machine
```
To actually run them headlessly (e.g. in CI), use a virtual framebuffer:
```bash
Xvfb :99 -screen 0 1024x768x16 &
DISPLAY=:99 pytest tests/test_gui.py
```

## Formula syntax

Both symbolic and plain-ASCII operators are accepted, so formulas can be typed on a normal
keyboard:

| Meaning | Symbols accepted |
|---|---|
| not | `!`  `~`  `¬`  `NOT` |
| and | `&`  `∧`  `AND` |
| or | `\|`  `∨`  `OR` |
| implies | `->`  `→` |
| iff | `<->`  `↔` |

Standard precedence, loosest to tightest: `<->`, `->` (right-associative), `\|`, `&`, `!`.
Parentheses override precedence as usual. `p | q & r` parses as `p | (q & r)`; `p -> q -> r`
parses as `p -> (q -> r)`.

## Truth tables

```python
from proplogic import parse_formula, generate_truth_table, is_tautology

f = parse_formula("(p -> q) <-> (!p | q)")
print(generate_truth_table(f).summary())
print(is_tautology(f))   # True -- this is the material implication law
```

## CNF conversion

The standard three-step algorithm: eliminate biconditionals, eliminate implications, push
negations to negation normal form (De Morgan's + double-negation elimination), then
distribute OR over AND.

```python
from proplogic import parse_formula, to_cnf, extract_clauses, clauses_to_string

cnf = to_cnf(parse_formula("p -> (q -> r)"))
clauses = extract_clauses(cnf)
print(clauses_to_string(clauses))   # (r ∨ ¬p ∨ ¬q)
```

Every conversion is checked for logical equivalence against the original formula via truth
table — not just on a handful of hand-picked examples, but exhaustively across every formula
of AST depth ≤ 2 over 3 variables (`test_cnf_is_logically_equivalent_to_original_exhaustively`
in `tests/test_cnf.py`, over 50 formulas checked).

## Resolution: satisfiability and entailment

```python
from proplogic import parse_formula, entails

result = entails([parse_formula("p"), parse_formula("p -> q")], parse_formula("q"))
print(result.unsatisfiable)   # True: entailment holds (premises & !conclusion is UNSAT)
for step in result.steps:
    print(step.clause1, "+", step.clause2, "->", step.resolvent)
```

To check whether premises entail a conclusion, the conclusion is negated and conjoined with
the premises; resolution then searches for the empty clause (a contradiction). Deriving it
proves the original premises entail the conclusion — the standard "proof by refutation"
reduction. The full proof trace for modus ponens:

```
(q ∨ ¬p)  +  (¬q)  ->  (¬p)
(q ∨ ¬p)  +  (p)   ->  (q)
(¬p)      +  (p)   ->  □
```

## Verified against known logical laws and cross-validated exhaustively

`tests/test_truth_table.py` checks ten classic tautologies (excluded middle, De Morgan's,
contrapositive, modus ponens/tollens, hypothetical syllogism, double negation) directly.
`tests/test_resolution.py` checks modus ponens, hypothetical syllogism, and modus tollens as
entailments, and confirms an invalid argument (`p ⊭ q`) is correctly rejected.

**The resolution-based SAT checker is cross-validated against brute-force truth-table SAT
exhaustively** — over every formula of AST depth ≤ 2 over 3 variables (100+ formulas) — not
just a few examples (`test_resolution_sat_matches_truth_table_sat_exhaustively`). This is
the same "generate broadly, check agreement between two independent methods" rigor pattern
used for Berlekamp-vs-brute-force in `polyring-fp` and the group-axiom cross-checks in
`ring-field-checker`.

## The GUI

Two tabs: **Formula** (truth table / CNF / resolution SAT check for a single formula) and
**Entailment** (multiple premises + a conclusion, checked via resolution refutation, with
the full proof trace shown). The GUI is deliberately thin — every button handler parses
input and calls a tested core-library function directly; no logic lives in `gui.py` that
isn't already covered by `tests/test_parser.py`, `test_truth_table.py`, `test_cnf.py`, and
`test_resolution.py` independently of the GUI. `tests/test_gui.py` exercises every handler
programmatically (as a click would) and checks the resulting widget state.

## Project layout

```
proplogic-sat/
├── pyproject.toml
├── conftest.py
├── src/proplogic/
│   ├── __init__.py
│   ├── formula.py        (AST: Var, Not, And, Or, Implies, Iff)
│   ├── parser.py         (tokenizer + recursive-descent parser)
│   ├── truth_table.py    (evaluate, generate_truth_table, is_tautology, ...)
│   ├── cnf.py            (to_cnf, extract_clauses)
│   ├── resolution.py     (resolve, resolution_refutation, entails)
│   └── gui.py            (Tkinter app; thin wiring only)
├── examples/
│   ├── truth_table_demo.py
│   ├── cnf_demo.py
│   └── resolution_demo.py
└── tests/
    ├── test_parser.py
    ├── test_truth_table.py
    ├── test_cnf.py
    ├── test_resolution.py
    └── test_gui.py        (skips cleanly without a display)
```

## Known limitations

- The resolution prover is the classic "given clause" algorithm with tautology exclusion —
  no subsumption elimination, no clause ordering heuristics, no unit propagation
  short-circuiting. It's a "lite" prover for small, hand-typed formulas (a handful of
  variables), not an industrial SAT solver; `resolution_refutation`'s `max_steps` guard
  raises an honest error rather than hanging or silently returning a wrong answer if a
  formula is too large for it.
- Truth-table generation is $O(2^n)$ in the number of variables, by definition — fine for
  the small formulas this project targets, impractical much beyond ~20 variables regardless
  of implementation.
- The parser accepts only propositional logic (no quantifiers, no predicates/first-order
  logic).
- The GUI's entailment tab parses each premise line independently; there's no way to save or
  load a set of formulas from a file.

## Possible extensions

- DPLL or CDCL as a second, more efficient satisfiability algorithm, cross-validated against
  both the truth-table and resolution methods already here
- Unit propagation and pure-literal elimination as resolution search optimizations
- First-order logic: quantifiers, predicates, and unification-based resolution
- A "proof visualization" mode in the GUI showing the resolution steps as a directed graph
