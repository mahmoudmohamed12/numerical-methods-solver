"""The two workspace pages: root finding and linear systems.

Each page collects inputs, runs the selected solver methods from
:mod:`solvers` (the numerical logic lives there, not here), and renders
comparison tables, per-method iteration history, and plots.
"""

import numpy as np
import sympy as sp
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDoubleSpinBox, QFormLayout, QGridLayout, QGroupBox,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QMessageBox, QPushButton, QSpinBox,
    QSplitter, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from solvers import LinearSolver, RootSolver, extract_root, make_function
from .plots import PlotWidget

# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------

def fmt_number(value):
    """Format scalars compactly; pass strings (like '-') through."""
    if isinstance(value, str):
        return value
    try:
        return f"{float(value):.10g}"
    except (TypeError, ValueError):
        return str(value)


def fmt_vector(value):
    arr = np.atleast_1d(np.asarray(value, dtype=float))
    return "[" + ", ".join(f"{x:.6g}" for x in arr) + "]"


def fmt_cell(value):
    if isinstance(value, np.ndarray):
        return fmt_vector(value)
    if isinstance(value, (list, tuple)) and value and not isinstance(value[0], str):
        try:
            return fmt_vector(value)
        except (TypeError, ValueError):
            pass
    return fmt_number(value)


# --------------------------------------------------------------------------
# Reusable widgets
# --------------------------------------------------------------------------

class HistoryViewer(QWidget):
    """Method selector + table showing one solver result's iteration history."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.combo = QComboBox()
        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.combo)
        layout.addWidget(self.table, 1)
        self.combo.currentIndexChanged.connect(self._show)

    def load_results(self, results):
        self.results = list(results)
        self.combo.blockSignals(True)
        self.combo.clear()
        for result in self.results:
            self.combo.addItem(result.method)
        self.combo.blockSignals(False)
        if self.results:
            self._show(0)
        else:
            self.table.setRowCount(0)
            self.table.setColumnCount(0)

    def _show(self, index):
        if not (0 <= index < len(self.results)):
            return
        history = self.results[index].history
        if not history:
            self.table.setRowCount(0)
            self.table.setColumnCount(0)
            return
        columns = list(history[0].keys())
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.setRowCount(len(history))
        for row_idx, row in enumerate(history):
            for col_idx, key in enumerate(columns):
                self.table.setItem(row_idx, col_idx,
                                   QTableWidgetItem(fmt_cell(row.get(key, ""))))
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)


class ComparisonTable(QTableWidget):
    """Summary table comparing all selected methods."""

    COLUMNS = ["Method", "Solution", "Converged", "Iterations",
               "Abs. Error", "Rel. Error (%)", "Message"]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.setColumnCount(len(self.COLUMNS))
        self.setHorizontalHeaderLabels(self.COLUMNS)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.horizontalHeader().setStretchLastSection(True)

    def load_results(self, results, solution_getter):
        self.setRowCount(len(results))
        for i, result in enumerate(results):
            last = result.history[-1] if result.history else {}
            values = [
                result.method,
                solution_getter(result),
                "Yes" if result.converged else "No",
                str(result.iterations),
                fmt_number(last.get("Absolute Error", "-")),
                fmt_number(last.get("Relative Error (%)", "-")),
                result.message,
            ]
            for j, text in enumerate(values):
                item = QTableWidgetItem(text)
                if j == 2:
                    item.setForeground(Qt.darkGreen if result.converged else Qt.darkRed)
                self.setItem(i, j, item)


def make_spin(value=0.0, minimum=-1e6, maximum=1e6, decimals=10, step=0.1):
    spin = QDoubleSpinBox()
    spin.setRange(minimum, maximum)
    spin.setDecimals(decimals)
    spin.setSingleStep(step)
    spin.setValue(value)
    return spin


# --------------------------------------------------------------------------
# Root-finding page
# --------------------------------------------------------------------------

class RootFindingPage(QWidget):
    """Select one or more root-finding methods and compare them."""

    METHODS = {
        "bisection":        ("Bisection",        [("a", -1.0), ("b", 2.0)]),
        "newton":           ("Newton-Raphson",   [("x0", 1.0)]),
        "secant":           ("Secant",           [("x0", 0.0), ("x1", 2.0)]),
        "modified_secant":  ("Modified Secant",  [("x0", -3.0), ("delta", 1e-4)]),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._results = []
        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        main_layout = QVBoxLayout(self)

        # ----- input area -----
        input_row = QHBoxLayout()

        problem_group = QGroupBox("Problem")
        problem_form = QFormLayout(problem_group)
        self.function_edit = QLineEdit("x**3 - x - 2")
        self.function_edit.setPlaceholderText("e.g. x**3 - x - 2, sin(x), exp(x) - 2")
        problem_form.addRow("f(x) =", self.function_edit)
        self.tol_spin = make_spin(value=1e-3, minimum=1e-12, maximum=1.0,
                                  decimals=12, step=0.001)
        problem_form.addRow("Tolerance", self.tol_spin)
        self.maxiter_spin = QSpinBox()
        self.maxiter_spin.setRange(1, 100000)
        self.maxiter_spin.setValue(100)
        problem_form.addRow("Max iterations", self.maxiter_spin)
        problem_form.addRow(QLabel("Use the variable x in the expression."))
        input_row.addWidget(problem_group, 1)

        methods_group = QGroupBox("Methods (select one or more)")
        methods_layout = QVBoxLayout(methods_group)
        self.method_checks = {}
        self.field_rows = {}
        self.field_spins = {}
        for key, (label, fields) in self.METHODS.items():
            checkbox = QCheckBox(label)
            if key in ("bisection", "newton", "secant"):
                checkbox.setChecked(True)
            self.method_checks[key] = checkbox
            methods_layout.addWidget(checkbox)

            row_widget = QWidget()
            row_layout = QHBoxLayout(row_widget)
            row_layout.setContentsMargins(20, 0, 0, 0)
            spins = {}
            for name, default in fields:
                row_layout.addWidget(QLabel(f"{name}:"))
                step = 0.01 if name == "delta" else 0.1
                spin = make_spin(value=default, step=step)
                spins[name] = spin
                row_layout.addWidget(spin)
            row_layout.addStretch(1)
            row_widget.setVisible(checkbox.isChecked())
            self.field_rows[key] = row_widget
            self.field_spins[key] = spins
            methods_layout.addWidget(row_widget)
            checkbox.toggled.connect(row_widget.setVisible)
        input_row.addWidget(methods_group, 2)

        solve_column = QVBoxLayout()
        self.solve_button = QPushButton("Solve")
        self.solve_button.setMinimumHeight(40)
        self.solve_button.clicked.connect(self.solve)
        solve_column.addWidget(self.solve_button)
        solve_column.addStretch(1)
        input_row.addLayout(solve_column)

        main_layout.addLayout(input_row)

        # ----- results area -----
        splitter = QSplitter(Qt.Horizontal)

        left_panel = QSplitter(Qt.Vertical)
        self.comparison = ComparisonTable()
        left_panel.addWidget(self._wrap("Comparison", self.comparison))
        self.history = HistoryViewer()
        left_panel.addWidget(self._wrap("Iteration history", self.history))
        splitter.addWidget(left_panel)

        right_panel = QSplitter(Qt.Vertical)
        self.function_plot = PlotWidget()
        self.convergence_plot = PlotWidget()
        right_panel.addWidget(self._wrap("Function plot", self.function_plot))
        right_panel.addWidget(self._wrap("Convergence", self.convergence_plot))
        splitter.addWidget(right_panel)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        main_layout.addWidget(splitter, 1)

    @staticmethod
    def _wrap(title, widget):
        box = QGroupBox(title)
        layout = QVBoxLayout(box)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.addWidget(widget)
        return box

    # -------------------------------------------------------------- solving
    def _parse_function(self):
        text = self.function_edit.text().strip()
        if not text:
            raise ValueError("Please enter a function f(x).")
        x = sp.Symbol("x")
        try:
            expr = sp.sympify(text)
        except (sp.SympifyError, SyntaxError) as exc:
            raise ValueError(f"Could not parse the expression: {exc}")
        extra = expr.free_symbols - {x}
        if extra:
            raise ValueError(
                "Use only the variable 'x'. Found: " + ", ".join(str(s) for s in extra))
        try:
            test = float(expr.subs(x, 1.2345))
        except Exception as exc:
            raise ValueError(f"The expression could not be evaluated: {exc}")
        if not np.isfinite(test):
            raise ValueError("The expression must give finite values.")
        return expr, x

    def solve(self):
        self._results = []
        try:
            expr, x = self._parse_function()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid input", str(exc))
            return

        selected = [key for key, cb in self.method_checks.items() if cb.isChecked()]
        if not selected:
            QMessageBox.warning(self, "No method selected",
                                "Select at least one method to run.")
            return

        f = make_function(expr, x)
        f_plot = sp.lambdify(x, expr, "numpy")
        solver = RootSolver(tol=self.tol_spin.value(),
                            max_iterations=self.maxiter_spin.value())

        errors = []
        for key in selected:
            try:
                spins = self.field_spins[key]
                if key == "bisection":
                    result = solver.bisection(f, spins["a"].value(), spins["b"].value())
                elif key == "newton":
                    result = solver.newton_raphson(f, spins["x0"].value())
                elif key == "secant":
                    result = solver.secant(f, spins["x0"].value(), spins["x1"].value())
                else:  # modified_secant
                    result = solver.modified_secant(f, spins["x0"].value(),
                                                    spins["delta"].value())
                self._results.append(result)
            except Exception as exc:
                errors.append(f"{self.METHODS[key][0]}: {exc}")

        if errors:
            QMessageBox.warning(self, "Some methods failed",
                                "\n".join(errors))

        if not self._results:
            return

        self.comparison.load_results(self._results, lambda r: fmt_number(extract_root(r)))
        self.history.load_results(self._results)
        self._plot(f_plot)

    def _plot(self, f_plot):
        # Choose an x-range that covers every initial value and every root.
        points = []
        for key, cb in self.method_checks.items():
            if cb.isChecked():
                points.extend(spin.value() for spin in self.field_spins[key].values())
        for result in self._results:
            try:
                points.append(extract_root(result))
            except Exception:
                pass
        x_min, x_max = min(points), max(points)
        span = max(x_max - x_min, 1e-6)
        pad = max(span * 0.25, 0.5)
        self.function_plot.plot_function(f_plot, x_min - pad, x_max + pad,
                                         self._results, extract_root)
        self.convergence_plot.plot_root_convergence(self._results)


# --------------------------------------------------------------------------
# Linear-systems page
# --------------------------------------------------------------------------

class LinearSystemsPage(QWidget):
    """Solve Ax = b with Jacobi and/or Gauss-Seidel and compare them."""

    EXAMPLE_A = [[10, -2, -1, -1],
                 [-2, 10, -1, -1],
                 [-1, -1, 10, -2],
                 [-1, -1, -2, 10]]
    EXAMPLE_B = [3, 15, 27, -9]
    EXAMPLE_X0 = [0, 0, 0, 0]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._results = []
        self._build_ui()
        self._rebuild_table(3)

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        main_layout = QVBoxLayout(self)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Size n:"))
        self.size_spin = QSpinBox()
        self.size_spin.setRange(2, 8)
        self.size_spin.setValue(3)
        self.size_spin.valueChanged.connect(self._rebuild_table)
        controls.addWidget(self.size_spin)

        controls.addWidget(QLabel("Tolerance:"))
        self.tol_spin = make_spin(value=1e-3, minimum=1e-12, maximum=1.0,
                                  decimals=12, step=0.001)
        controls.addWidget(self.tol_spin)
        controls.addWidget(QLabel("Max iterations:"))
        self.maxiter_spin = QSpinBox()
        self.maxiter_spin.setRange(1, 100000)
        self.maxiter_spin.setValue(100)
        controls.addWidget(self.maxiter_spin)

        self.jacobi_check = QCheckBox("Jacobi")
        self.jacobi_check.setChecked(True)
        self.gs_check = QCheckBox("Gauss-Seidel")
        self.gs_check.setChecked(True)
        controls.addWidget(self.jacobi_check)
        controls.addWidget(self.gs_check)

        self.example_button = QPushButton("Load example")
        self.example_button.clicked.connect(self._load_example)
        controls.addWidget(self.example_button)

        self.solve_button = QPushButton("Solve")
        self.solve_button.setMinimumHeight(28)
        self.solve_button.clicked.connect(self.solve)
        controls.addWidget(self.solve_button)
        controls.addStretch(1)
        main_layout.addLayout(controls)

        hint = QLabel("Columns A1..An are the columns of matrix A, then b (right-hand "
                      "side), then x0 (initial guess).")
        hint.setStyleSheet("color: #6b7280;")
        main_layout.addWidget(hint)

        self.matrix_table = QTableWidget()
        main_layout.addWidget(self.matrix_table, 1)

        splitter = QSplitter(Qt.Horizontal)
        left_panel = QSplitter(Qt.Vertical)
        self.comparison = ComparisonTable()
        left_panel.addWidget(RootFindingPage._wrap("Comparison", self.comparison))
        self.history = HistoryViewer()
        left_panel.addWidget(RootFindingPage._wrap("Iteration history", self.history))
        splitter.addWidget(left_panel)

        right_panel = QSplitter(Qt.Vertical)
        self.convergence_plot = PlotWidget()
        right_panel.addWidget(RootFindingPage._wrap("Convergence", self.convergence_plot))
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        main_layout.addWidget(splitter, 1)

    # ------------------------------------------------------------- matrix IO
    def _rebuild_table(self, n):
        self.matrix_table.setRowCount(n)
        self.matrix_table.setColumnCount(n + 2)
        headers = [f"A{j + 1}" for j in range(n)] + ["b", "x0"]
        self.matrix_table.setHorizontalHeaderLabels(headers)
        self.matrix_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        for i in range(n):
            for j in range(n):
                self.matrix_table.setItem(i, j, QTableWidgetItem("1" if i == j else "0"))
            self.matrix_table.setItem(i, n, QTableWidgetItem("0"))
            self.matrix_table.setItem(i, n + 1, QTableWidgetItem("0"))

    def _load_example(self):
        n = len(self.EXAMPLE_A)
        self.size_spin.setValue(n)
        for i in range(n):
            for j in range(n):
                self.matrix_table.setItem(i, j, QTableWidgetItem(str(self.EXAMPLE_A[i][j])))
            self.matrix_table.setItem(i, n, QTableWidgetItem(str(self.EXAMPLE_B[i])))
            self.matrix_table.setItem(i, n + 1,
                                      QTableWidgetItem(str(self.EXAMPLE_X0[i])))

    def _read_system(self):
        n = self.matrix_table.rowCount()
        A, b, x0 = [], [], []
        for i in range(n):
            row = []
            for j in range(n + 2):
                item = self.matrix_table.item(i, j)
                text = item.text().strip() if item else ""
                if not text:
                    raise ValueError(f"Empty cell at row {i + 1}, column {j + 1}.")
                try:
                    value = float(text)
                except ValueError:
                    raise ValueError(
                        f"Invalid number '{text}' at row {i + 1}, column {j + 1}.")
                if not np.isfinite(value):
                    raise ValueError(f"Value at row {i + 1}, column {j + 1} is not finite.")
                if j < n:
                    row.append(value)
                elif j == n:
                    b.append(value)
                else:
                    x0.append(value)
            A.append(row)
        return A, b, x0

    # -------------------------------------------------------------- solving
    def solve(self):
        self._results = []
        try:
            A, b, x0 = self._read_system()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid input", str(exc))
            return

        selected = []
        if self.jacobi_check.isChecked():
            selected.append(("Jacobi", "jacobi"))
        if self.gs_check.isChecked():
            selected.append(("Gauss-Seidel", "gauss_seidel"))
        if not selected:
            QMessageBox.warning(self, "No method selected",
                                "Select Jacobi and/or Gauss-Seidel.")
            return

        solver = LinearSolver(tol=self.tol_spin.value(),
                              max_iterations=self.maxiter_spin.value())
        errors = []
        for label, method_name in selected:
            try:
                result = getattr(solver, method_name)(A, b, x0=x0)
                self._results.append(result)
            except Exception as exc:
                errors.append(f"{label}: {exc}")

        if errors:
            QMessageBox.warning(self, "Some methods failed", "\n".join(errors))
        if not self._results:
            return

        self.comparison.load_results(
            self._results, lambda r: fmt_vector(np.asarray(r.value, dtype=float)))
        self.history.load_results(self._results)
        self.convergence_plot.plot_linear_convergence(self._results)
