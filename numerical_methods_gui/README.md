# Numerical Methods GUI (PySide6)

A desktop application for comparing numerical methods:
root finding (Bisection, Newton-Raphson, Secant, Modified Secant) and
linear systems (Jacobi, Gauss-Seidel), with tables and Matplotlib plots.

## Setup (Windows)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Project structure

```
main.py            entry point
solvers.py         numerical algorithms (RootSolver, LinearSolver, SolverResult)
gui/               PySide6 windows, pages, and matplotlib plots
```
