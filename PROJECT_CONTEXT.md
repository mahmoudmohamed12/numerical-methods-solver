# PROJECT CONTEXT — Numerical Methods GUI

Last updated: 2026-12-11

## Project structure

```text
numerical_methods_gui/
├── main.py              # entry point (QApplication + MainWindow)
├── solvers.py           # numerical algorithms + validation + result model
├── requirements.txt
├── README.md
├── PROJECT_CONTEXT.md
└── gui/
    ├── __init__.py      # empty; marks gui as a top-level package
    ├── main_window.py   # sidebar navigation + QStackedWidget
    ├── pages.py         # RootFindingPage and LinearSystemsPage
    └── plots.py         # Matplotlib widgets embedded in Qt
```

The `.venv` lives one level up, at `D:\files and shit\Math3 project\.venv`
(not inside `numerical_methods_gui`).

## Architecture

- The project is **flat**: `solvers.py` is a top-level module and `gui/` is a
  top-level package. There is no parent package around `gui`.
- `main.py` inserts its own directory into `sys.path`, then imports
  `gui.main_window`. Because of that, GUI code imports the solver with
  `from solvers import ...` (absolute top-level import).
- Solver logic is isolated in `solvers.py`; pages only orchestrate inputs,
  call solvers, and render results. Plot rendering is isolated in `gui/plots.py`.

## Application execution flow

1. `main.py` creates `QApplication`, applies Fusion style + `APP_STYLESHEET`.
2. `MainWindow` builds a sidebar and a `QStackedWidget` with:
   - `RootFindingPage` (index 0)
   - `LinearSystemsPage` (index 1)
3. Sidebar buttons switch pages and manage the checked state.
4. Root page:
   - Parses `f(x)` with SymPy (`x` is the only allowed variable).
   - Builds a callable via `make_function`.
   - Runs selected `RootSolver` methods.
   - Fills `ComparisonTable`, `HistoryViewer`, function plot, convergence plot.
5. Linear page:
   - Reads `A`, `b`, `x0` from an editable `QTableWidget`.
   - Runs selected `LinearSolver` methods (Jacobi / Gauss-Seidel).
   - Fills comparison/history tables and a convergence plot.

## Implemented numerical algorithms

- **Bisection** — bracketing; requires sign change, aborts if no bracket.
- **Newton-Raphson** — symbolic derivative via SymPy; requires a callable that
  supports symbolic input (`make_function` does).
- **Secant** — two initial guesses.
- **Modified Secant** — point plus relative `delta`.
- **Jacobi** — stationary iteration for `Ax = b`.
- **Gauss-Seidel** — stationary iteration using updated components immediately.

Shared pieces:
- `prepare_root` validates interval endpoints, finiteness, and bracketing.
- `prepare_linear` validates square matrix, dimensions, finiteness, nonzero
  diagonal, and initial guess.
- `run_root_iterations` / `run_iterations` own iteration, error computation, and
  convergence (`absolute successive-step error <= tol`).
- `SolverResult` holds `method`, `value`, `converged`, `iterations`, `history`,
  `message`.
- `extract_root` normalizes the final scalar estimate across methods.
- `make_function` returns numeric floats for numeric input and SymPy expressions
  for symbolic input (used by Newton's derivative).

## GUI components and responsibilities

- `MainWindow` (`gui/main_window.py`): window, sidebar, page switching,
  global stylesheet.
- `RootFindingPage` (`gui/pages.py`): function/tolerance/max-iteration inputs,
  per-method initial-value fields, method checkboxes, solve action, result render.
- `LinearSystemsPage` (`gui/pages.py`): size selector, editable matrix/`b`/`x0`
  table, example loader, method checkboxes, solve action, result render.
- `ComparisonTable`: summary of all selected methods.
- `HistoryViewer`: method selector plus per-iteration table.
- `PlotWidget` (`gui/plots.py`): Matplotlib canvas + navigation toolbar;
  function plot and semi-log convergence plots.

## Dependencies

`requirements.txt`:

```text
PySide6>=6.6
matplotlib>=3.8
numpy>=1.26
pandas>=2.0
sympy>=1.12
tabulate>=0.9
```

Installed in parent `.venv` (verified): Python 3.14.7, PySide6 6.12.1,
matplotlib 3.11.2, numpy 2.5.5, pandas 3.1.2, sympy 1.14.0, tabulate 0.10.0.
`pip check` reports no broken requirements.

Note: the Conda base `python` (`C:\Users\Mahmoud\miniconda3\python.exe`) does
**not** have PySide6. Use the `.venv` interpreter explicitly (see commands).

## Completed fixes

1. **ImportError: attempted relative import beyond top-level package**
   - Cause: `gui/pages.py` used `from ..solvers` while `gui` is a top-level
     package, so `..` pointed above the package root.
   - Fix: changed to `from solvers import LinearSolver, RootSolver,
     extract_root, make_function`.
2. **NameError: `NavigationToolbar2QT` is not defined**
   - Cause: `gui/plots.py` imported it `as NavigationToolbar` but instantiated
     the original name.
   - Fix: instantiate `NavigationToolbar(self.canvas, self)`.
3. **UnboundLocalError when root methods hit max iterations**
   - Cause: the shared fallthrough return used undefined `x`/`delta` for
     bisection/newton/secant.
   - Fix: each method branch now returns its own non-converged `SolverResult`
     with the correct latest estimate and `"Maximum iterations reached."`.
4. **UnboundLocalError in secant numerical-error path**
   - Cause: exception handler referenced undefined `x_old`.
   - Fix: return the last known `[x0, x1]` estimate instead.
5. **Tolerance spin boxes rounded below `1e-10` to `0.0`**
   - Cause: `make_spin(..., minimum=1e-12)` used `decimals=10`.
   - Fix: tolerance spin boxes now use `decimals=12`, so `1e-12` is usable and
     solvers no longer receive `tol <= 0` from normal input.

## Known issues / remaining risks

- Changing the linear-system size rebuilds the table and discards entered values.
- No convergence-guarantee check for Jacobi/Gauss-Seidel (no spectral-radius or
  diagonal-dominance test). Singular or hostile systems can diverge or converge
  to one of many solutions.
- Zero diagonal is rejected outright (no row pivoting).
- Newton re-differentiates symbolically on every iteration (correct but slower).
- Root function plot x-range includes the modified-secant `delta` as a point.
- Stopping tests use successive-step error, not function residual.
- No automated test suite; only manual/headless smoke checks.
- Root-finding `name` input requires the variable to be `x`.
- `solvers.py` imports pandas/tabulate for export helpers not used by the GUI.

## Exact commands

Set location to the project:

```powershell
Set-Location -LiteralPath "D:\files and shit\Math3 project\numerical_methods_gui"
```

Run the app using the actual virtual environment (recommended):

```powershell
& "..\.venv\Scripts\python.exe" main.py
```

Or activate first, then run:

```powershell
& "..\.venv\Scripts\Activate.ps1"
python main.py
```

Compile check:

```powershell
& "..\.venv\Scripts\python.exe" -m compileall -q .
```

Solver self-check (prints convergence for all four root methods):

```powershell
& "..\.venv\Scripts\python.exe" solvers.py
```

Dependency check:

```powershell
& "..\.venv\Scripts\python.exe" -m pip check
& "..\.venv\Scripts\python.exe" -m pip list
```

Headless GUI smoke test (PowerShell):

```powershell
$env:QT_QPA_PLATFORM = "offscreen"
& "..\.venv\Scripts\python.exe" -c "import sys; from PySide6.QtWidgets import QApplication; from gui.main_window import MainWindow; app=QApplication(sys.argv); w=MainWindow(); w.root_page.solve(); w.linear_page._load_example(); w.linear_page.solve(); print('GUI smoke OK')"
```

## Change log

- 2026-12-11: Initial audit; fixed relative import, toolbar name error,
  non-convergence/exception paths, and tolerance precision; created this file.
