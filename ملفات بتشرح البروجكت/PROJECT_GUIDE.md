# Project Guide

Consolidated guide for the Numerical Methods Solver (GUI). This merges architecture/context, code explanation, GUI explanation, and the Python/functions reference.

> Note: Plotting/visualization was removed. The app keeps the PySide6 GUI and displays results in tables.

---

# Part A — Project Context / Architecture

# PROJECT CONTEXT — Numerical Methods Solver (Complete Repository)

Last updated: 2026-12-14

This file is a **technical architecture and responsibility map** for the whole repository. For deeper detail see: `CODE_EXPLANATION.md`, `GUI_EXPLANATION.md`, `NUMERICAL_METHODS_THEORY.md`, `PYTHON_FUNCTIONS_REFERENCE.md`.

---

## 1) Repository purpose

A desktop application (PySide6) that helps users apply numerical methods to:
- **Root finding** for single-variable equations `f(x)=0` (with expression parsing).
- **Iterative solution of linear systems** `A x = b`.

The codebase separates **numerical computation** (`expression.py`, `solvers.py`) from **presentation/interaction** (`gui/*`, `main.py`).

---

## 2) Top-level files and directories

| Path | Role |
|------|------|
| `main.py` | Entrypoint: creates `QApplication`, applies style, shows `MainWindow`, runs event loop. Adjusts `sys.path` so `gui` is importable. |
| `expression.py` | Parses user strings into SymPy expressions for variable `x` with strict validation (`ExpressionError`). |
| `solvers.py` | `SolverResult`, validation (`prepare_linear`, `prepare_root`), drivers (`run_iterations`, `run_root_iterations`), step functions, `LinearSolver`, `RootSolver`, `make_function`, `extract_root`, demo `__main__`. |
| `gui/__init__.py` | Package marker (empty). |
| `gui/main_window.py` | `MainWindow` (sidebar + `QStackedWidget`), `APP_STYLESHEET` (QSS). |
| `gui/pages.py` | `RootFindingPage`, `LinearSystemsPage`, `HistoryViewer`, `ComparisonTable`, formatting helpers. |
| `tests/__init__.py` | Package marker. |
| `tests/test_expression.py` | `unittest` tests for parsing and root-solver integration (no Qt). |
| `requirements.txt` | Python dependencies. |
| `README.md` | Overview, installation, and run instructions. |
| `PROJECT_GUIDE.md` | This consolidated architecture/code/GUI/functions guide. |
| `NUMERICAL_METHODS_THEORY.md` | Mathematical theory, formulas, and method explanations. |
| `VIVA_QUESTIONS.md` | Consolidated viva and technical discussion Q&A. |

---

## 3) High-level architecture

```
User
  └─> main.py (QApplication)
        └─> gui.main_window.MainWindow
              ├─> gui.pages.RootFindingPage
              │     ├─> expression.parse_expression
              │     ├─> solvers.make_function
              │     ├─> solvers.RootSolver
              │     ├─> solvers.extract_root
              └─> gui.pages.LinearSystemsPage
                    ├─> solvers.LinearSolver
```

- **Numerical core** has no PySide6 dependency (`expression.py`, `solvers.py`). GUI and tests call into it.
- **No plotting/visualization**: the app uses only tables/text for results.
- **Tests** (`tests/test_expression.py`) import `expression`, `solvers` only.

---

## 4) Module responsibilities (detailed)

### `expression.py`
- Token validation (`_validate_tokens`) against `_ALLOWED_NAMES`, `_ALLOWED_OPERATORS`; rejects strings/stray error tokens.
- Parse via SymPy `parse_expr` with `standard_transformations + (convert_xor, implicit_multiplication_application)`, restricted `local_dict`.
- Ensures at most variable `x` appears; if constant expression, validates finite real (`_check_constant_is_real`).
- Public: `ExpressionError`, `parse_expression(text, variable="x") -> (expr, symbol)`, `SUPPORTED_FUNCTIONS`, `supported_functions_text()`.

### `solvers.py`
- `SolverResult`: holds `method, value, converged, iterations, history, message`; `values` property normalizes output shape; `to_dataframe()`, `to_table()`.
- Validation: `prepare_linear(A,b,x0)`, `prepare_root(func,a,b)`.
- Drivers: `run_iterations` (linear, ∞-norm successive error), `run_root_iterations` (method branches for bisection/newton/secant/modified secant).
- Steps: `jacobi_step`, `gauss_seidel_step`, `bisection_step`, `newton_step` (symbolic diff + lambdify + safety checks), `secant_step`, `modified_secant_step`.
- Classes: `LinearSolver`, `RootSolver` (validate `tol`, `max_iterations`).
- Helpers: `make_function(expr,var)`, `extract_root(result)`.
- Script demo: `if __name__ == "__main__":` runs four root methods on `x**3-x-2`.

### `main.py`
- Path bootstrap for `gui` package, then `QApplication` setup, show `MainWindow`.

### `gui/main_window.py`
- `APP_STYLESHEET`: global QSS.
- `MainWindow`: builds sidebar (`NavButton`s), vertical divider, `QStackedWidget` with `RootFindingPage` (0) and `LinearSystemsPage` (1); `_switch_page` syncs selection.

### `gui/pages.py`
- Formatting: `fmt_number`, `fmt_vector`, `fmt_cell`, `make_spin`.
- `HistoryViewer`: combo + table for `result.history`.
- `ComparisonTable`: fixed columns summarizing methods (uses `solution_getter`).
- `RootFindingPage`: parses expression, builds functions, runs selected `RootSolver` methods, updates comparison/history tables; handles errors via `QMessageBox`.
- `LinearSystemsPage`: editable system table, read/validate cells, runs `LinearSolver` methods, updates UI.

### Plotting
- No plotting/visualization module is included (removed by design to keep the app lightweight).

### `tests/test_expression.py`
- Covers parsing, function semantics, validation errors, and solver integration cases (including domain/error reporting expectations).

---

## 5) Data flow (runtime)

1. **Startup:** `main.py` → `QApplication` → `MainWindow` → pages constructed and added to stack.
2. **Root solve:** GUI fields → `parse_expression` → `make_function` → `RootSolver.*` → `SolverResult` list → comparison/history tables.
3. **Linear solve:** table cells → `_read_system()` → `LinearSolver.jacobi/gauss_seidel` → `SolverResult` list → comparison/history tables.
4. **Errors:** validation/parse/solver exceptions are caught in UI layers and shown via `QMessageBox.warning` (and/or recorded in `SolverResult.message` for numerical failures).

---

## 6) Dependencies (from `requirements.txt`)

- `PySide6>=6.6`, `numpy>=1.26`, `sympy>=1.12`.

**Runtime relevance:** numerical core needs NumPy/SymPy; GUI needs PySide6. `pandas`/`tabulate` are not required (optional export helpers in `solvers.py` import them lazily only if called).

---

## 7) Known issues / limitations (from code inspection)

- No convergence guarantees or prechecks for iterative linear solvers; zero diagonal rejected; no pivoting.
- Newton: symbolic differentiation repeated per `newton_step` call.
- Stopping is successive-step based, not residual-based (`|f|`, `||Ax-b||`) in drivers.
- Modified Secant fragile if `x==0` or poor `delta`.
- Bisection uses exact float `==0` checks in places.
- `SolverResult.value` type varies by method/path; `extract_root` prefers history keys then falls back.
- Export helpers (`to_dataframe`/`to_table`) import pandas/tabulate lazily only when called; they are not used by the GUI.

---

## 8) How to verify quickly

```powershell
python -m unittest discover -s tests -v
python main.py
```

(Adjust for your virtual environment / interpreter.)

---

## 9) Related documents

- `README.md` (overview/run)
- `PROJECT_GUIDE.md` (this consolidated guide)
- `NUMERICAL_METHODS_THEORY.md` (math)
- `VIVA_QUESTIONS.md` (viva prep)

---

# Part B — Code Explanation (File/Function Level)

# Code Explanation (All Python Files) — Line/Block-Level Reference

> This document explains the **actual source code** in the repository. It does **not** modify code. For GUI theory see `GUI_EXPLANATION.md`; for numerical theory see `NUMERICAL_METHODS_THEORY.md`.

---

## 1) `main.py`

### Purpose
Application entrypoint: sets up `QApplication`, applies style, shows `MainWindow`, starts Qt event loop.

### Imports
- `os`, `sys`: filesystem/path and interpreter args/exit.
- `PySide6.QtWidgets.QApplication`: Qt application class.
- `.gui.main_window import APP_STYLESHEET, MainWindow`: GUI window and global stylesheet (relative import in terms of package layout? In file: `from gui.main_window import ...` after modifying `sys.path` to the script directory? Wait — look at actual file):
  Actual `main.py` does:
  ```python
  sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
  ...
  from gui.main_window import APP_STYLESHEET, MainWindow
  ```
  So it imports from the `gui` package found on `sys.path` (the project folder).

### `main()`
- `QApplication(sys.argv)`: creates app instance (required).
- `setStyle("Fusion")`: unified look.
- `setStyleSheet(APP_STYLESHEET)`: global QSS.
- `MainWindow()` then `show()`.
- `sys.exit(app.exec())`: enter event loop; exit process with loop return code.

### `if __name__ == "__main__": main()`
Standard script guard.

---

## 2) `expression.py`

### Purpose
Safe parsing of user math strings into SymPy expressions for variable `x` (whitelisted functions/constants, no arbitrary Python eval via SymPy namespace abuse by user input beyond validation).

### Module docstring
Explains engine (`parse_expr`), security/validation idea, implicit mult and `^`, conventions (radians, `ln`, `log` base 10 etc., case-sensitive).

### Imports
- `io`, `math`, `tokenize`: tokenization of input string, math checks (`isfinite`), tokenize utilities.
- `sympy as sp`.
- `sympy.parsing.sympy_parser`: `convert_xor`, `implicit_multiplication_application`, `parse_expr`, `standard_transformations`.

### `class ExpressionError(ValueError)`
Custom exception for user-facing parse/validation errors.

### Helper functions
- `_ln(value)`: returns `sp.log(value)` (natural log).
- `_log(value, base=None)`: if `base is None` returns `sp.log(value, 10)` else `sp.log(value, base)`. (Implements “log is base-10 by default” behavior in this wrapper.)
- `_log10(value)`: `sp.log(value, 10)`.
- `_log2(value)`: `sp.log(value, 2)`.

### Data structures
- `_FUNCTIONS`: dict mapping names to callables/SymPy functions (`ln`, `log`, `log10`, `log2`, trig, `sqrt`, `exp`, `abs`, hyperbolic).
- `_CONSTANTS`: `{"pi": sp.pi, "e": sp.E, "E": sp.E}`.
- `_ALLOWED_NAMES`: `frozenset(_FUNCTIONS) | frozenset(_CONSTANTS) | {"x"}`.
- `_ALLOWED_OPERATORS`: frozenset of `+ - * / ** ^ ( ) ,`.
- `_TRANSFORMATIONS`: `standard_transformations + (convert_xor, implicit_multiplication_application)`.
- `SUPPORTED_FUNCTIONS`: tuple of display strings (note `"log (base 10)"` is descriptive text, not the parsed name string except the name is `log`).

### `supported_functions_text()`
Returns `", ".join(SUPPORTED_FUNCTIONS)`.

### `_validate_tokens(text)`
- Tokenizes via `tokenize.generate_tokens(io.StringIO(text).readline)`.
- Catches `TokenError`/`SyntaxError` -> raises `ExpressionError("Malformed expression: ...")`.
- For each token:
  - `NAME` not in `_ALLOWED_NAMES` -> `ExpressionError` listing allowed usage.
  - `OP` not in `_ALLOWED_OPERATORS` -> `ExpressionError`.
  - `STRING` -> not supported.
  - `ERRORTOKEN` with non-space content -> unsupported character.
- Purpose: reject dangerous/unknown constructs before SymPy parsing with custom namespace.

### `_check_constant_is_real(expr)`
- If `expr` has no `x`, constant expression: tries `complex(sp.N(expr))`. On conversion errors -> `ExpressionError("does not evaluate to a finite real number.")`.
- If real or imag not finite -> error.
- If `abs(imag) > 1e-12` -> treated as complex-valued (error).  
This prevents accepting constants like `ln(-1)`, `sqrt(-4)`, `1/0` etc. as valid constant expressions.

### `parse_expression(text, variable="x")`
- Validates type is `str`; strips. Empty -> error.
- Calls `_validate_tokens(text)`.
- Builds `symbol = sp.Symbol(variable)`, `local_dict` from functions/constants plus `local_dict[variable]=symbol`.
- Calls `parse_expr(text, local_dict=local_dict, transformations=_TRANSFORMATIONS, evaluate=True)`. Catches exceptions -> `ExpressionError("Could not parse...")` (re-raises `ExpressionError` if already that type).
- Ensures result is `sp.Basic`. Computes `extra = expr.free_symbols - {symbol}`; if non-empty lists unknown variables found.
- If `symbol` not in `free_symbols`: calls `_check_constant_is_real(expr)`.
- Returns `(expr, symbol)`.

---

## 3) `solvers.py`

### Purpose
Numerical algorithms, validation, iteration drivers, `SolverResult`, helpers `make_function`, `extract_root`, demo in `__main__`.

### Imports
`sympy as sp`, `numpy as np`, `collections.abc.Sequence`. (`pandas`/`tabulate` are imported lazily inside optional export helpers.)

### `class SolverResult`
- `__init__(self, method, value, converged, iterations, history, message)`: stores fields.
- `@property values`: if `np.ndarray` -> `.tolist()`; if `Sequence` and not `str`/`bytes` -> `list(value)`; else `[value]`.
- `to_dataframe(self)`: lazily imports pandas and returns `pd.DataFrame(self.history)`.
- `to_table(self, style="grid")`: lazily imports tabulate and returns a formatted table string.

### Validation functions
- `prepare_linear(A,b,x0)`: converts to float arrays, checks square 2D, shape of `b`, finiteness, no zero diagonal (`np.diag(A)==0` any), sets default `x0` zeros if None, checks `x0` shape/finite. Returns `(A,b,x0)`.
- `prepare_root(func,a,b)`: floats, finite, `a<b`, evaluates `f(a),f(b)` in try/except catching `ArithmeticError,FloatingPointError,ValueError,TypeError` -> `ValueError("Cannot evaluate f at the interval endpoints: ...")`. Checks finite. If `f_a==0` returns `(a,b,a)`. If `f_b==0` returns `(a,b,b)`. If same sign -> `ValueError("f(a) and f(b) must have opposite signs.")`. Else returns `(a,b,None)`.

### `run_iterations(method,x0,step_function,tol,max_iterations)`
Linear driver: copies `x`, appends iter0 row, loops k>=1:
- `x_old = x.copy()`, under `np.errstate(divide/invalid/over='raise')` calls `x = step_function(x_old)`, checks `np.all(np.isfinite(x))` else raises `FloatingPointError("Non-finite result.")`.
- On `ArithmeticError,FloatingPointError` returns `SolverResult(..., converged=False, iterations=k-1, ..., message=f"Numerical error: {e}")`.
- Computes `abs_error = ||x-x_old||_∞`, `rel_error = abs_error/denom*100` if denom!=0 else `"-"`, appends row.
- If `abs_error <= tol` returns converged `"Convergence achieved."`.
- End of loop returns not converged `"Maximum iterations reached."`.

### `run_root_iterations(method,func,step_function,values,tol,max_iterations)`
- Validates `values` finite array.
- **bisection**: expects flow via `_solve` in `RootSolver` to have used `prepare_root`; here calls `step_function(func, values[0], values[1]) -> (a,b,x)`, records iter0. Loop: saves `x_old=x`, guarded step; if `func(x)==0` records exact row and returns converged `"Exact root found."` (abs/rel 0). On arith errors returns non-converged with `x_old`. Computes `abs_err=|x-x_old|`, `rel_err=round(|abs_err/x|*100,2)` if `x!=0` else `"-"`, appends, stops if `<=tol`.
- **newton**: `x=values` (scalar), iter0 row. Loop guarded step `x = step_function(func,x)`, checks finite else raises `FloatingPointError`, on errors returns with `x_old`. Error vs `x_old`, stop if `<=tol`.
- **secant**: `x0,x1=values[0],values[1]`, iter0. Loop computes `x_new = step_function(func,x0,x1)`; on error returns `[x0,x1]` with message. `abs_err=|x_new-x1|`, `rel_err` based on `x1`. Updates pair, appends, stops if `<=tol` returns value `[x0,x1]`.
- **modified_secant**: `x,delta=values[0],values[1]`, iter0. Computes `x_new = step_function(func,x,delta)`, error vs `x`, updates `x`, appends. Stops if `<=tol` returns value `[x,delta]` (note: keeps `delta` in returned value tuple as coded). Max iter returns `[x,delta]`.
- Unknown method returns non-converged `"Unknown method."`.

### Step functions
- `jacobi_step(A,b,x)`: returns `(b - (A@x - np.diag(A)*x)) / np.diag(A)`.
- `gauss_seidel_step(A,b,x)`: copies `x_new = x.copy()`, for each i computes lower/upper sums using `x_new[:i]` and `x[i+1:]`, updates `x_new[i]`.
- `bisection_step(func,a,b)`: `c=(a+b)/2`, evaluates `f(c),f(a)`, if `f(c)==0` returns `(c,c,c)`, if sign differs sets `b=c` else `a=c`, returns `(a,b,c)`.
- `newton_step(func,x0)`: symbolic `x=sp.Symbol('x')`, `df_expr = sp.diff(func(x),x)`. If `df_expr.has(sp.Derivative)` raises `FloatingPointError`. Lambdifies, on Exception wraps to `FloatingPointError`. Returns `x0 - func(x0)/df(x0)`.
- `secant_step(func,x0,x1)`: returns `x1 - (func(x1)*((x0-x1)/(func(x0)-func(x1))))`.
- `modified_secant_step(func,x,delta=1e-6)`: returns `x - ((delta*x*func(x)) / (func(x+delta*x)-func(x)))`.

### `LinearSolver`
- `__init__`: validates `tol` finite>0; `max_iterations` must be int (not bool) and >=1 else `ValueError`.
- `_solve`: calls `prepare_linear`, runs `run_iterations` with step wrapping `step_function(A,b,x)`.
- `jacobi`/`gauss_seidel`: call `_solve` with method names and step functions.

### `RootSolver`
- `__init__`: same `tol`/`max_iterations` validation as `LinearSolver`.
- `_solve`: validates finite `values`; method-specific shape checks; for bisection calls `prepare_root`, if `endpoint_root is not None` returns converged result `"Root found at interval endpoint."`; then `run_root_iterations`.
- Public: `bisection`, `newton_raphson`, `secant`, `modified_secant` (modified passes `[x,delta]`).

### `make_function(expr,var)`
- If `isinstance(v, sp.Basic)` returns `expr.subs(var,v)`.
- Else lambdifies with `"numpy"`, evaluates under `np.errstate` catching errors -> `FloatingPointError`. Converts to `np.asarray(result)`, if complex and max imag > 1e-12 raises `FloatingPointError("... not real-valued ...")`, takes real, casts to float array, if not all finite raises, returns `float(array)`.
- (Note: returns Python float for numeric scalar results after checks.)

### `extract_root(result)`
- If `result.history` non-empty, looks up keys in order `("Midpoint (x)","x1","x")` in last row and returns `float(...)` if present.
- Else converts `result.value`: NumPy array -> `float(value.flat[0])`; sequence (not str/bytes) -> `float(value[0])`; else `float(value)`.

### `__main__`
Demo: runs four root methods on `lambda x: x**3-x-2` and prints via `extract_root`.

---

## 4) `gui/__init__.py`
Empty file (marks package).

---

## 5) `gui/main_window.py`
(Explained in `GUI_EXPLANATION.md`.) Key points: `APP_STYLESHEET` (QSS), `MainWindow` builds sidebar + stacked pages, `_switch_page` syncs buttons and `QStackedWidget` index.

---

## 6) `gui/pages.py`
(Explained in `GUI_EXPLANATION.md`.) Contains helpers, `HistoryViewer`, `ComparisonTable`, `RootFindingPage`, `LinearSystemsPage`.

---

## 7) `tests/test_expression.py`
### Purpose
Automated tests for expression parsing and integration with root solvers (no PySide6).

### Key parts
- `build(text)`: parses via `parse_expression`, returns `(make_function(expr,symbol), expr)`.
- `value(text,x=0.0)`: evaluates `f(x)`.
- Test classes: `ParseBasics`, `Functions`, `ValidationErrors`, `SolverIntegration`. Asserts include approximate equality, rejection via `ExpressionError`, solver convergence checks using `RootSolver` and `extract_root`, and that certain domain/pole cases are reported as non-converged with specific message substrings (e.g. `"Numerical error"`, `"differentiable"`).

## 8) Removed modules
- `gui/plots.py` was removed. Plotting/visualization (Matplotlib) is intentionally not part of this lightweight GUI version.

---

# Part C — GUI Explanation (PySide6)

# GUI Explanation (PySide6 / Qt) — Complete Project Reference

> This section explains the **actual GUI implementation** in this repository (`main.py`, `gui/main_window.py`, `gui/pages.py`). It maps Qt/PySide6 concepts to this code. No plotting/visualization module is included.

---

## 1) What is GUI programming?

GUI (Graphical User Interface) programming builds interactive applications where users act through windows, buttons, fields, and tables instead of only a text console. In event-driven GUI toolkits, the program runs an **event loop** that waits for user/system events (clicks, key presses, timers) and dispatches them to handlers (slots/callbacks).

---

## 2) What is Qt? What is PySide6?

- **Qt**: A cross-platform C++ framework for building GUI and application infrastructure (widgets, layouts, signals/slots, graphics, etc.).

This project uses **widgets** (`QMainWindow`, `QWidget`, buttons, tables, spin boxes, etc.), **layouts**, and **signals/slots** (e.g. `clicked.connect(...)`, `currentIndexChanged.connect(...)`, `valueChanged.connect(...)`). Results are shown in tables (comparison + iteration history).

---

## 3) Application lifecycle (this project)

### Entry point: `main.py`
```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PySide6.QtWidgets import QApplication
from gui.main_window import APP_STYLESHEET, MainWindow

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(APP_STYLESHEET)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
```

Step by step:
- Ensures the project directory is on `sys.path` so `gui` package imports work regardless of CWD.
- Creates `QApplication(sys.argv)`: the Qt application object (required once per GUI app). Manages event loop, app-wide settings, style.
- `app.setStyle("Fusion")`: sets a consistent cross-platform style.
- `app.setStyleSheet(APP_STYLESHEET)`: applies a global QSS (Qt Style Sheets) string defined in `gui/main_window.py`.
- `MainWindow()` constructed, `show()` displays it.
- `sys.exit(app.exec())`: starts the Qt event loop (`exec()` / `exec_` in older API naming conceptually); returns the exit code when the app quits.

---

## 4) `QMainWindow` — `gui/main_window.py`

Class: `MainWindow(QMainWindow)`

### Purpose
Top-level window: hosts a sidebar navigation area and a `QStackedWidget` that switches between `RootFindingPage` and `LinearSystemsPage`.

### Key structure (from code)
- `self.setWindowTitle("Numerical Methods Solver")`, `self.resize(1240, 800)`.
- Central widget is a plain `QWidget` with horizontal `QHBoxLayout` `outer` (margins/spacing zero).
- Adds sidebar widget (`_build_sidebar()`), then a vertical line `QFrame` divider, then `QStackedWidget` `self.stack`.
- Pages: `self.root_page = RootFindingPage()` (index 0), `self.linear_page = LinearSystemsPage()` (index 1), added in that order.
- Sets first nav button checked: `self.nav_buttons[0].setChecked(True)`.

### Sidebar (`_build_sidebar`)
- Fixed width `215`, object name `Sidebar`.
- Vertical layout contains: title label `AppTitle`, subtitle `AppSubtitle`, then for each of `("Root Finding", "Linear Systems")` creates a `QPushButton` with object name `NavButton`, checkable, connected to `lambda checked, i=index: self._switch_page(i)`. Stored in `self.nav_buttons`.
- Stretch, then footer label `SideFooter`.

### Page switching
- `_switch_page(self, index)`: loops buttons, sets `setChecked(i == index)`, then `self.stack.setCurrentIndex(index)`.  
  This is manual synchronization (buttons are checkable but not using `QButtonGroup` exclusivity in the shown code; logic enforces visual state).

### Stylesheet `APP_STYLESHEET`
Large QSS string applying fonts, colors, styles for `QGroupBox`, `QLineEdit`, `QSpinBox`, `QDoubleSpinBox`, `QComboBox`, `QTableWidget`, `QPushButton`, `QCheckBox`, headers, sidebar IDs (`#Sidebar`, `#AppTitle`, `#NavButton`, etc.). Applied globally in `main.py`.

---

## 5) `gui/pages.py` — overview

Contains shared helpers, reusable widgets, and two page widgets:
- `RootFindingPage(QWidget)`
- `LinearSystemsPage(QWidget)`

It imports numerical logic from `solvers` and `expression.parse_expression`.

---

## 6) Shared helpers in `pages.py`

### `fmt_number(value)`
- If `str`, returns as-is (used for `"-"` etc.).
- Tries `float(value)`, formats as `f"{float(value):.10g}"`, on failure returns `str(value)`.

### `fmt_vector(value)`
- `np.atleast_1d(np.asarray(value, dtype=float))`, joins with `", "` inside `[ ... ]`, each formatted `"{x:.6g}"`.

### `fmt_cell(value)`
- If NumPy array -> `fmt_vector`.
- If list/tuple non-empty and first element not `str`, tries `fmt_vector` inside try/except.
- Else `fmt_number`.

### `make_spin(value=0.0, minimum=-1e6, maximum=1e6, decimals=10, step=0.1)`
Returns a configured `QDoubleSpinBox` with range, decimals, single step, initial value.

---

## 7) `HistoryViewer(QWidget)`

### Purpose
Shows iteration history for solver results: a `QComboBox` to pick a method/result, and a `QTableWidget` (read-only) displaying `history` rows.

### Key members
- `self.combo = QComboBox()`
- `self.table = QTableWidget()` with `setEditTriggers(QTableWidget.NoEditTriggers)`, vertical header hidden.
- Layout: vertical, adds combo then table (stretch 1).
- Signal: `self.combo.currentIndexChanged.connect(self._show)`.

### `load_results(self, results)`
- Stores `self.results = list(results)`.
- Blocks combo signals, clears items, adds `result.method` for each.
- Unblocks, if results call `_show(0)`, else clears table rows/cols.

### `_show(self, index)`
- If invalid index returns.
- Takes `self.results[index].history`. If empty clears table.
- Else sets columns to `list(history[0].keys())`, sets headers, fills cells via `fmt_cell(row.get(key, ""))`.
- Sets column resize to contents and stretches last section.

---

## 8) `ComparisonTable(QTableWidget)`

### Purpose
Summary table of compared methods. Columns fixed: `Method, Solution, Converged, Iterations, Abs. Error, Rel. Error (%), Message`.

### `load_results(self, results, solution_getter)`
- Sets row count to `len(results)`.
- For each result: `last = result.history[-1] if result.history else {}`; builds values including `solution_getter(result)`, converged text `"Yes"/"No"`, `str(result.iterations)`, last errors via `fmt_number`, `result.message`.
- Sets items; if column 2 (Converged), sets foreground green if converged else red (`Qt.darkGreen`/`Qt.darkRed`).

---

## 9) `RootFindingPage(QWidget)`

### Purpose
UI for root-finding: enter `f(x)`, tolerance, max iterations; select methods and their initial values; solve; show comparison and iteration history.

### Class data
`METHODS` dict maps keys to `(label, fields_list)`:
- `bisection`: `[("a",-1.0),("b",2.0)]`
- `newton`: `[("x0",1.0)]`
- `secant`: `[("x0",0.0),("x1",2.0)]`
- `modified_secant`: `[("x0",-3.0),("delta",1e-4)]`

### UI build (`_build_ui`)
- `function_edit` (`QLineEdit`, default `"x**3 - x - 2"`), placeholder text.
- `tol_spin`: `make_spin(value=1e-3, minimum=1e-12, maximum=1.0, decimals=12, step=0.001)`.
- `maxiter_spin`: `QSpinBox` 1..100000, default 100.
- Hint label (word wrap) listing supported functions/constants and radians/note about `log` base 10 etc. (text matches `expression` behavior).
- Methods group: for each method a `QCheckBox`; default checked for bisection, newton, secant. For each, a row widget with labeled `QDoubleSpinBox`s for that method’s fields (step 0.01 for `delta`, else 0.1). Checkbox `toggled` connects to `row_widget.setVisible`. Stored in `self.method_checks`, `self.field_rows`, `self.field_spins`.
- Solve button calls `self.solve`.
- Results: vertical splitter with `ComparisonTable` (top) and `HistoryViewer` (bottom).

### `_parse_function(self)`
Calls `parse_expression(self.function_edit.text())` (from `expression`). Returns `(expr, symbol)` or raises `ValueError` caught by caller.

### `solve(self)`
- Clears `self._results`.
- Tries to parse expression via `_parse_function()`; on `ValueError` shows warning dialog and returns.
- Collects selected method keys where checkbox checked; if none warns and returns.
- Builds `f = make_function(expr, x)`. Creates `RootSolver(tol=..., max_iterations=...)`.
- For each selected method reads spin values and calls the corresponding `RootSolver` method (`bisection`, `newton_raphson`, `secant`, `modified_secant`). Appends results; on exceptions appends error strings to `errors` list and after loop shows warning if any errors occurred.
- If no results returns.
- Calls `comparison.load_results(self._results, lambda r: fmt_number(extract_root(r)))` and `history.load_results(self._results)`.

### Static helper `_wrap(title, widget)`
Creates a `QGroupBox` with title, vertical layout, adds widget — used to wrap tables with group titles.

---

## 10) `LinearSystemsPage(QWidget)`

### Purpose
Solve `A x=b` with Jacobi and/or Gauss–Seidel using an editable table: columns `A1..An, b, x0`, rows = equations/variables.

### State
- Example data: `EXAMPLE_A`, `EXAMPLE_B`, `EXAMPLE_X0` (4x4 example).
- `_results` list.

### UI
- Controls row: size `QSpinBox` (2..8, default 3) connected to `_rebuild_table`; tolerance spin (same style as root page: decimals 12); max iterations spin; checkboxes `Jacobi`, `Gauss-Seidel` (default checked); buttons `Load example` (`_load_example`), `Solve` (`solve`).
- Hint label about table columns.
- `matrix_table` (`QTableWidget`) expands (stretch in layout).
- Bottom area: vertical splitter with comparison (top) and iteration history (bottom).

### `_rebuild_table(self, n)`
- Sets rows=n, cols=n+2, headers `A1..An,b,x0`. Horizontal header stretches.
- Fills diagonal of A block with `"1"`, off-diagonal with `"0"`, `b` column `"0"`, `x0` column `"0"` (as strings in items).

### `_load_example(self)`
- Sets size to 4, fills from example arrays.

### `_read_system(self)`
- Reads each cell as text; empty -> `ValueError("Empty cell at row ..., column ...")`. Converts to `float`; non-finite -> error. Splits into `A` (n×n), `b` (n), `x0` (n). Returns `(A,b,x0)`. Raises `ValueError` on bad input.

### `solve(self)`
- Clears results, reads system via `_read_system()` (on `ValueError` shows warning). Determines selected methods (`jacobi`, `gauss_seidel`). If none warns. Creates `LinearSolver(tol, max_iterations)`. For each, calls `getattr(solver, method_name)(A,b,x0=x0)`, appends results or collects error messages. Shows warnings if any failed. If none returns. Sets comparison using `fmt_vector(np.asarray(r.value,dtype=float))` and loads history.

---

## 11) Plotting (removed)
The previous Matplotlib-based plotting widgets were removed. The GUI now presents results through comparison and iteration-history tables only.

---

## 12) Signals and slots used (summary)
- `QPushButton.clicked` -> lambdas/methods (`_switch_page`, `solve`, `_load_example`, etc.).
- `QCheckBox.toggled` -> `setVisible` on method option rows (root page).
- `QComboBox.currentIndexChanged` -> `HistoryViewer._show`.
- `QSpinBox.valueChanged` -> `LinearSystemsPage._rebuild_table`.

---

## 13) Data flow (high level)
- User input (widgets) -> page reads values -> calls `expression.parse_expression` (root) and/or builds numeric inputs -> calls `solvers.RootSolver` / `solvers.LinearSolver` -> receives `SolverResult` list -> updates `ComparisonTable` and `HistoryViewer`. No direct solver calls from `MainWindow` except through pages.

---

## 14) Common viva points (GUI)
- **Why `QApplication` once?** Manages the event loop and app-wide resources; required before creating most Qt widgets.
- **What is `exec()`?** Starts the event loop; blocks until app quits (returns exit code).
- **Signals/slots**: Qt’s callback mechanism (type-safe in Qt’s meta-object system); here used via PySide6 signal objects’ `.connect()`.
- **Why `blockSignals(True/False)` in `HistoryViewer.load_results`?** Prevents `currentIndexChanged` from firing while repopulating the combo.
- **How are results shown without plots?** Through `ComparisonTable` (summary) and `HistoryViewer` (per-iteration rows from `SolverResult.history`).

---

# Part D — Python Functions / Libraries Reference

# Python Functions & Libraries Reference (Project-Focused)

> Explains **libraries/modules and important functions/methods actually used** in this repo, plus key Python/OOP terms you may be asked about in a viva. Examples are small and/or tied to this project.

---

## 1) Python built-ins and core language terms (used/askable)

### `sys`
- Origin: standard library (`sys`).
- Used in `main.py`: `sys.path.insert(0, ...)`, `sys.exit(app.exec())`, `sys.argv` passed to `QApplication`.
- `sys.path`: list of module search paths.
- `sys.argv`: command-line args list.
- `sys.exit(code)`: raises `SystemExit` to terminate process with code.

### `os`
- Used in `main.py`: `os.path.abspath(__file__)`, `os.path.dirname(...)` to add project dir to `sys.path`.

### `__name__`, `__main__`
- `if __name__ == "__main__":` runs code only when executed as script (seen in `main.py`, `solvers.py`, `tests/test_expression.py`).

### `isinstance(obj, type_or_tuple)`
- Checks type. Used in `solvers.make_function` (`isinstance(v, sp.Basic)`), `SolverResult.values` checks for `np.ndarray`, `Sequence`, excludes `str`/`bytes`.

### `try / except / else / finally` (concept)
- Used throughout: e.g. `expression._validate_tokens` catches `TokenError/SyntaxError`; `solvers.prepare_root` catches evaluation errors and re-raises `ValueError`; `make_function` catches eval errors -> `FloatingPointError`.

### `raise`
- Raise exceptions (`raise ValueError(...)`, `raise ExpressionError(...)`, `raise FloatingPointError(...)`).

### `return`
- Returns values from functions/methods.

### `lambda`
- Used in `gui/pages.py`: `lambda checked, i=index: self._switch_page(i)`, `lambda x: step_function(A,b,x)`, `lambda r: fmt_number(extract_root(r))` etc. (anonymous function).

### `*args, **kwargs` (*conceptual note*)
- Not heavily used in this codebase’s core functions except normal params; you should know meaning: `*args` collects positional args tuple, `**kwargs` collects keyword args dict. (Askers may test terminology.)

### List/dict/set comprehensions and literals
- Used: list comprehensions in tests? (tests use loops/asserts; code uses dict/list literals like `_FUNCTIONS = {...}`, list appends). Example: `[f"{j+1}" ...]` in `pages.py` uses a list comprehension: `[f"A{j + 1}" for j in range(n)]`.

### Type hints
- Not extensively annotated in this codebase (mostly unannotated). You may be asked generally: type hints (e.g. `def f(x: float) -> float:`) document expected types for readers/tools; they are not enforced at runtime by Python by default.

### `None`
- Used as sentinel/default (e.g. `x0=None` in `LinearSolver.jacobi`, `base=None` in `_log`).

### Boolean expressions
- Standard comparisons, `and`/`or`/`not` implied in conditions (e.g. `if a >= b:`, `if not np.all(np.isfinite(x)): ...`).

### Mutable vs immutable (concept)
- Lists/dicts are mutable; tuples/strings/floats/ints are immutable. Example: `x_new = x.copy()` in NumPy gives a copy (array mutable object) to avoid mutating original unexpectedly.

### `@property`
- Used in `SolverResult.values` (`@property def values(self): ...`) so it can be accessed like an attribute.

### `@staticmethod` (*not used here*)
- Not present; be ready to explain: a method that does not receive `self` or `cls` automatically (belongs to class namespace).

### `__init__`
- Constructors in classes (`SolverResult.__init__`, `LinearSolver.__init__`, Qt widgets `__init__(self, parent=None)` calling `super().__init__(parent)`).

### `super()`
- Used in Qt classes: `super().__init__(parent)` or `super().__init__()` to call parent initializer (e.g. `HistoryViewer(QWidget)` calls `super().__init__(parent)`).

---

## 2) NumPy (`numpy as np`)

Used heavily in `solvers.py` and arrays in GUI tables.

Common functions/methods in project:
- `np.array(..., dtype=float)`: convert to float array.
- `np.ndarray.ndim`, `.shape`: shape checks (`A.ndim != 2 or A.shape[0] != A.shape[1]`).
- `np.isfinite(...)`, `np.all(...)`, `np.any(...)`: validity checks.
- `np.diag(A)`, `np.diag(A)*x`: diagonal extraction/scaling in Jacobi implementation.
- `np.linalg.norm(x, ord=np.inf)`: infinity norm for errors.
- `np.errstate(divide="raise", invalid="raise", over="raise")`: context manager to treat FP issues as exceptions.
- `np.sign(...)`: sign checks in bisection logic.
- `np.asarray(...)`, `np.atleast_1d(...)`: coercion in helpers.
- `np.iscomplexobj(...)`: detect complex results in `make_function`.
- `np.linspace(...)`: NumPy array helper (general). Not used by the current GUI (no plotting).
- `np.seterr(...)` is not used; `np.errstate` is used.
- `float(np.array(...).flat[0])` style used in `extract_root` fallback.

Project example: linear error `np.linalg.norm(x-x_old, ord=np.inf)`.

---

## 3) SymPy (`sympy as sp`)

Used in `expression.py` and `solvers.py`.

Key uses:
- `sp.Symbol('x')`: create symbolic variable.
- `sp.diff(func(x), x)`: symbolic derivative in Newton.
- `sp.lambdify(x, expr, "numpy")`: create numeric callable from expression.
- `sp.Basic`: base class check (`isinstance(v, sp.Basic)`).
- `expr.subs(var, v)`: symbolic substitution for Newton’s step when passing symbolic (project does `func(x_sym)` then uses result in `newton_step` via `make_function` design — see `make_function`: if numeric input evaluates lambdified; if `v` is `sp.Basic` returns `expr.subs(var,v)`. In `newton_step` they call `func(x0)` where `func` is the numeric wrapper from `make_function(expr,symbol)` in typical use? Wait: in `RootSolver` flow, `func` passed around is the callable from `make_function(expr,x)`. So `make_function` returns that callable. Then `newton_step` does `df = sp.lambdify(x, df_expr); return x0 - (func(x0)/ df(x0))`. Also `make_function` has a branch: if `v` is `sp.Basic` returns symbolic substitution — that branch is there (maybe for other uses); in normal numeric Newton loop they pass floats, so lambdify path of `make_function` is used for `func(x0)`, and `newton_step` builds its own derivative lambdified `df`. Yes.)
- `sp.N(expr)`: numeric evaluation to complex/float in `expression._check_constant_is_real`.
- `sp.pi`, `sp.E`, `sp.sin`, `sp.cos`, etc., used in `_FUNCTIONS`/`_CONSTANTS`.
- `expr.free_symbols`: check extra variables.
- `expr.has(sp.Derivative)`: detect unsimplified derivatives (safety check).
- Parsing: `sympy.parsing.sympy_parser.parse_expr`, `standard_transformations`, `convert_xor`, `implicit_multiplication_application`.

---

## 4) pandas (`pd`)

- Optional lazy import in `SolverResult.to_dataframe(self)`: `pd.DataFrame(self.history)` returns a DataFrame of iteration history dicts.
- pandas is not listed in `requirements.txt` and is not used by the GUI.

---

## 5) tabulate

- Optional lazy import in `SolverResult.to_table`: `tabulate.tabulate(self.history, headers="keys", tablefmt=style, showindex=False)`.
- tabulate is not listed in `requirements.txt` and is not used by the GUI.

---

## 6) Plotting (removed)

- No plotting library is used. Results are displayed in Qt tables (`ComparisonTable`, `HistoryViewer`).

---

## 7) PySide6 (Qt for Python)

### Modules used
- `PySide6.QtCore.Qt`: alignment/flags/enums (e.g. `Qt.Horizontal`, `Qt.darkGreen`, `Qt.NoItemFlags` context? In code: `Qt.darkGreen`, `Qt.darkRed`, `Qt.NoEditTriggers` is accessed as `QTableWidget.NoEditTriggers` in some places? Check: in `HistoryViewer` they do `QTableWidget.NoEditTriggers`; in `ComparisonTable` same. `Qt.Horizontal` used for splitters. Also imported `Qt` in `pages.py`: `from PySide6.QtCore import Qt` then use `Qt.Horizontal`, `Qt.darkGreen`, `Qt.darkRed`.)
- `PySide6.QtWidgets`: many classes — `QApplication, QWidget, QMainWindow, QVBoxLayout, QHBoxLayout, QFormLayout, QSplitter, QFrame, QLabel, QPushButton, QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox, QCheckBox, QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox`.

Key patterns in code:
- Layouts: `QVBoxLayout`, `QHBoxLayout`, `QFormLayout`, `QGridLayout` with `addWidget`, `addLayout`, `setContentsMargins`, `setSpacing`, `addStretch`.
- Signals: `button.clicked.connect(handler)`, `checkbox.toggled.connect(...)`, `combo.currentIndexChanged.connect(...)`, `spin.valueChanged.connect(...)`.
- Tables: `setRowCount`, `setColumnCount`, `setHorizontalHeaderLabels`, `setItem(row,col,QTableWidgetItem(text))`, `item(i,j).text()`, `horizontalHeader().setSectionResizeMode(...)`, `setEditTriggers(QTableWidget.NoEditTriggers)`, `verticalHeader().setVisible(False)`.
- Dialogs: `QMessageBox.warning(parent, title, message)`.
- Splitters: `QSplitter(Qt.Horizontal or Qt.Vertical)`, `addWidget`, `setStretchFactor`.
- Styling: `setStyleSheet(...)`, object names via `setObjectName(...)` for QSS selectors.

---

## 8) `collections.abc.Sequence`

- Used in `SolverResult.values`: `isinstance(self.value, Sequence) and not isinstance(self.value, (str, bytes))` to treat general sequences as list-like (but exclude strings/bytes).

---

## 9) `io`, `tokenize` (in `expression.py`)

- `io.StringIO(text).readline` passed to `tokenize.generate_tokens` to tokenize a string.
- `tokenize.TokenError`, token types like `tokenize.NAME`, `tokenize.OP`, `tokenize.STRING`, `tokenize.ERRORTOKEN` used in validation.

---

## 10) Small project examples (quick)

- Parse and solve (root): see `README.md` example using `parse_expression`, `make_function`, `RootSolver`, `extract_root`.
- Linear solve: `LinearSolver().gauss_seidel(A,b)`.
- GUI signal: `self.solve_button.clicked.connect(self.solve)` connects button click to method.
