"""
test_gui.py
-----------
Smoke tests for the Tkinter GUI: every button handler is exercised
programmatically (as a click would trigger it) and checked against the same
expected results the core-library tests already verify independently.

These require a display (a real one, or Xvfb: `Xvfb :99 & DISPLAY=:99
pytest tests/test_gui.py`). They're skipped automatically if constructing a
Tk root fails, so the rest of the suite runs fine in a headless environment
with no X server at all.
"""

import pytest

tk = pytest.importorskip("tkinter")

try:
    _root = tk.Tk()
    _root.destroy()
    _HAS_DISPLAY = True
except Exception:
    _HAS_DISPLAY = False

pytestmark = pytest.mark.skipif(not _HAS_DISPLAY, reason="no display available for Tkinter")


@pytest.fixture
def app():
    from proplogic.gui import PropLogicApp
    application = PropLogicApp()
    application.update()
    yield application
    application.destroy()


def test_app_constructs(app):
    assert app.title() == "Propositional Logic SAT-lite"


def test_truth_table_handler(app):
    app.formula_entry.delete(0, "end")
    app.formula_entry.insert(0, "p | !p")
    app._on_truth_table()
    app.update()
    assert app.result_label.cget("text") == "TAUTOLOGY"
    assert "T | T" in app.output_text.get("1.0", "end")


def test_truth_table_handler_contradiction(app):
    app.formula_entry.delete(0, "end")
    app.formula_entry.insert(0, "p & !p")
    app._on_truth_table()
    app.update()
    assert app.result_label.cget("text") == "CONTRADICTION"


def test_cnf_handler(app):
    app.formula_entry.delete(0, "end")
    app.formula_entry.insert(0, "p -> q")
    app._on_cnf()
    app.update()
    output = app.output_text.get("1.0", "end")
    assert "CNF" in output
    assert "p" in output and "q" in output


def test_resolution_handler_unsatisfiable(app):
    app.formula_entry.delete(0, "end")
    app.formula_entry.insert(0, "p & !p")
    app._on_resolution()
    app.update()
    assert app.result_label.cget("text") == "UNSATISFIABLE"


def test_resolution_handler_satisfiable(app):
    app.formula_entry.delete(0, "end")
    app.formula_entry.insert(0, "p | q")
    app._on_resolution()
    app.update()
    assert app.result_label.cget("text") == "SATISFIABLE"


def test_entailment_handler_valid_argument(app):
    app.premises_text.delete("1.0", "end")
    app.premises_text.insert("1.0", "p\np -> q")
    app.conclusion_entry.delete(0, "end")
    app.conclusion_entry.insert(0, "q")
    app._on_entailment()
    app.update()
    assert app.entailment_result_label.cget("text") == "ENTAILMENT HOLDS"


def test_entailment_handler_invalid_argument(app):
    app.premises_text.delete("1.0", "end")
    app.premises_text.insert("1.0", "p")
    app.conclusion_entry.delete(0, "end")
    app.conclusion_entry.insert(0, "q")
    app._on_entailment()
    app.update()
    assert app.entailment_result_label.cget("text") == "DOES NOT ENTAIL"


def test_parse_error_returns_none_without_crashing(app, monkeypatch):
    # _parse_or_report calls messagebox.showerror on failure, which opens a
    # real blocking modal dialog -- mocked here so the automated test suite
    # doesn't hang waiting for a click that will never come.
    from tkinter import messagebox
    monkeypatch.setattr(messagebox, "showerror", lambda *a, **k: None)
    result = app._parse_or_report("p & & q")
    assert result is None
