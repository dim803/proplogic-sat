"""
gui.py
------
A Tkinter desktop app wrapping the proplogic core library. Kept
deliberately thin: every button handler parses input, calls a tested
core-library function, and renders the result -- no logic lives here that
isn't already covered by tests/test_*.py against the core modules.

Run with:  python -m proplogic.gui
       or: proplogic-gui   (after `pip install -e .`)
"""

from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox

from .parser import parse_formula, ParseError
from .truth_table import generate_truth_table, is_tautology, is_contradiction
from .cnf import to_cnf, extract_clauses, clauses_to_string
from .resolution import resolution_refutation, entails


class PropLogicApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Propositional Logic SAT-lite")
        self.geometry("820x600")
        self._build_widgets()

    # ------------------------------------------------------------------ #
    # Layout
    # ------------------------------------------------------------------ #

    def _build_widgets(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=8, pady=8)

        self._build_single_formula_tab(notebook)
        self._build_entailment_tab(notebook)

    def _build_single_formula_tab(self, notebook):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Formula")

        input_frame = ttk.Frame(tab)
        input_frame.pack(fill="x", padx=8, pady=8)

        ttk.Label(input_frame, text="Formula:").pack(side="left")
        self.formula_entry = ttk.Entry(input_frame)
        self.formula_entry.pack(side="left", fill="x", expand=True, padx=6)
        self.formula_entry.insert(0, "(p -> q) & (q -> r) & p & !r")

        hint = ttk.Label(
            tab,
            text="Operators: ! ~ (not)   & (and)   | (or)   -> (implies)   <-> (iff)   "
                 "-- words NOT/AND/OR also accepted",
            foreground="gray",
        )
        hint.pack(anchor="w", padx=8)

        button_frame = ttk.Frame(tab)
        button_frame.pack(fill="x", padx=8, pady=6)
        ttk.Button(button_frame, text="Truth Table", command=self._on_truth_table).pack(side="left", padx=4)
        ttk.Button(button_frame, text="Convert to CNF", command=self._on_cnf).pack(side="left", padx=4)
        ttk.Button(button_frame, text="Check SAT (Resolution)", command=self._on_resolution).pack(side="left", padx=4)

        self.result_label = ttk.Label(tab, text="", font=("TkDefaultFont", 10, "bold"))
        self.result_label.pack(anchor="w", padx=8, pady=(4, 0))

        self.output_text = tk.Text(tab, wrap="none", font=("TkFixedFont", 10))
        self.output_text.pack(fill="both", expand=True, padx=8, pady=8)

    def _build_entailment_tab(self, notebook):
        tab = ttk.Frame(notebook)
        notebook.add(tab, text="Entailment")

        ttk.Label(tab, text="Premises (one per line):").pack(anchor="w", padx=8, pady=(8, 0))
        self.premises_text = tk.Text(tab, height=6, font=("TkFixedFont", 10))
        self.premises_text.pack(fill="x", padx=8, pady=4)
        self.premises_text.insert("1.0", "p -> q\nq -> r\np")

        conclusion_frame = ttk.Frame(tab)
        conclusion_frame.pack(fill="x", padx=8, pady=4)
        ttk.Label(conclusion_frame, text="Conclusion:").pack(side="left")
        self.conclusion_entry = ttk.Entry(conclusion_frame)
        self.conclusion_entry.pack(side="left", fill="x", expand=True, padx=6)
        self.conclusion_entry.insert(0, "r")

        ttk.Button(tab, text="Check Entailment", command=self._on_entailment).pack(anchor="w", padx=8, pady=6)

        self.entailment_result_label = ttk.Label(tab, text="", font=("TkDefaultFont", 10, "bold"))
        self.entailment_result_label.pack(anchor="w", padx=8)

        self.entailment_output = tk.Text(tab, wrap="none", font=("TkFixedFont", 10))
        self.entailment_output.pack(fill="both", expand=True, padx=8, pady=8)

    # ------------------------------------------------------------------ #
    # Handlers -- each parses input, calls the tested core library, renders
    # ------------------------------------------------------------------ #

    def _parse_or_report(self, text: str):
        try:
            return parse_formula(text)
        except ParseError as e:
            messagebox.showerror("Parse error", str(e))
            return None

    def _on_truth_table(self):
        formula = self._parse_or_report(self.formula_entry.get())
        if formula is None:
            return
        table = generate_truth_table(formula)
        tag = []
        if is_tautology(formula):
            tag.append("TAUTOLOGY")
        if is_contradiction(formula):
            tag.append("CONTRADICTION")
        self.result_label.config(text=" / ".join(tag) if tag else "")
        self._set_output(self.output_text, table.summary())

    def _on_cnf(self):
        formula = self._parse_or_report(self.formula_entry.get())
        if formula is None:
            return
        cnf_formula = to_cnf(formula)
        clauses = extract_clauses(cnf_formula)
        self.result_label.config(text="")
        text = f"CNF (formula form):\n  {cnf_formula!r}\n\nCNF (clause set):\n  {clauses_to_string(clauses)}"
        self._set_output(self.output_text, text)

    def _on_resolution(self):
        formula = self._parse_or_report(self.formula_entry.get())
        if formula is None:
            return
        clauses = extract_clauses(to_cnf(formula))
        try:
            result = resolution_refutation(clauses)
        except RuntimeError as e:
            messagebox.showerror("Resolution error", str(e))
            return
        self.result_label.config(text="SATISFIABLE" if not result.unsatisfiable else "UNSATISFIABLE")
        lines = [f"{len(result.steps)} resolution step(s):"]
        for step in result.steps:
            lines.append(f"  {clauses_to_string(frozenset({step.clause1}))}  +  "
                          f"{clauses_to_string(frozenset({step.clause2}))}  ->  "
                          f"{clauses_to_string(frozenset({step.resolvent}))}")
        self._set_output(self.output_text, "\n".join(lines))

    def _on_entailment(self):
        premise_lines = [l.strip() for l in self.premises_text.get("1.0", "end").splitlines() if l.strip()]
        premises = []
        for line in premise_lines:
            f = self._parse_or_report(line)
            if f is None:
                return
            premises.append(f)
        conclusion = self._parse_or_report(self.conclusion_entry.get())
        if conclusion is None:
            return

        try:
            result = entails(premises, conclusion)
        except RuntimeError as e:
            messagebox.showerror("Resolution error", str(e))
            return

        self.entailment_result_label.config(
            text="ENTAILMENT HOLDS" if result.unsatisfiable else "DOES NOT ENTAIL"
        )
        lines = [f"{len(result.steps)} resolution step(s) (refuting premises \u2227 \u00ac conclusion):"]
        for step in result.steps:
            lines.append(f"  {clauses_to_string(frozenset({step.clause1}))}  +  "
                          f"{clauses_to_string(frozenset({step.clause2}))}  ->  "
                          f"{clauses_to_string(frozenset({step.resolvent}))}")
        self._set_output(self.entailment_output, "\n".join(lines))

    @staticmethod
    def _set_output(widget: tk.Text, text: str):
        widget.delete("1.0", "end")
        widget.insert("1.0", text)


def main():
    app = PropLogicApp()
    app.mainloop()


if __name__ == "__main__":
    main()
