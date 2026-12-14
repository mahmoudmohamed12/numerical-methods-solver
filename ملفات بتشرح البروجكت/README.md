# Numerical Methods Solver (Desktop Application)

A lightweight PySide6 desktop application for numerical methods. Users enter inputs in the GUI, choose one or more methods, run the solvers, and view convergence status and iteration tables. Plotting/visualization is not included.

## Features

### Numerical core

- Root finding with `RootSolver`: Bisection, Newton-Raphson, Secant, Modified Secant.
- Linear systems `A x = b` with `LinearSolver`: Jacobi, Gauss-Seidel.
- Safe expression parsing for `f(x)` via `expression.parse_expression` with a restricted namespace, implicit multiplication, and `^` converted to exponentiation.
- Structured results via `SolverResult`: method, value, convergence flag, iteration count, history, and message.

### GUI

- Sidebar navigation between **Root Finding** and **Linear Systems** pages.
- Root Finding page: enter `f(x)`, tolerance, maximum iterations, select methods, and provide method-specific initial values.
- Linear Systems page: editable `n x n` matrix table with `b` and `x0` columns, example loader, tolerance, maximum iterations, and method selection.
- Results shown in a comparison table and an iteration-history table.
- Multiple algorithms can be selected and compared at once.

## Implemented numerical methods

### Root finding (`solvers.RootSolver`)

- **Bisection**: bracketed root finding; requires opposite signs at the endpoints unless an endpoint is already a root.
- **Newton-Raphson**: uses a symbolic derivative computed with SymPy.
- **Secant**: uses two initial guesses.
- **Modified Secant**: uses one initial point and a relative perturbation `delta`.

### Linear systems (`solvers.LinearSolver`)

- **Jacobi**: iterative update using the previous iterate.
- **Gauss-Seidel**: iterative update using the newest available components.

## Expression conventions

- Variable: `x` only.
- Operators: `+ - * / ** ^` and parentheses.
- Implicit multiplication is supported, for example `2x`, `2(x+1)`, `(x+1)(x-1)`.
- Trigonometry uses radians.
- `ln` is natural logarithm; `log` and `log10` are base 10; `log2` is base 2.
- Supported functions include `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sqrt`, `exp`, `abs`, `sinh`, `cosh`, `tanh`, `ln`, `log`, `log10`, and `log2`.

## Project structure

```text
.
├── .gitignore
├── README.md
├── PROJECT_GUIDE.md
├── NUMERICAL_METHODS_THEORY.md
├── VIVA_QUESTIONS.md
├── requirements.txt
├── main.py
├── expression.py
├── solvers.py
├── gui/
│   ├── __init__.py
│   ├── main_window.py
│   └── pages.py
├── tests/
│   ├── __init__.py
│   └── test_expression.py
└── .venv/                  # local environment, ignored by Git
```

## Requirements

`requirements.txt` contains:

```text
PySide6>=6.6
numpy>=1.26
sympy>=1.12
```

Install into a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the application

From the project root:

```powershell
python main.py
```

With the explicit environment Python:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Run tests

```powershell
python -m unittest discover -s tests -v
```

## Documentation

- `PROJECT_GUIDE.md`: architecture, important files, code/GUI explanation, and Python functions.
- `NUMERICAL_METHODS_THEORY.md`: mathematical theory, formulas, and method explanations.
- `VIVA_QUESTIONS.md`: technical discussion questions and answers for project preparation.

## Known limitations

- Jacobi and Gauss-Seidel have no convergence prechecks; zero diagonal entries are rejected.
- Newton-Raphson recomputes the symbolic derivative on each step.
- Stopping is based on successive-step error, not residual norms.
- Modified Secant can fail when `x == 0` or when `delta` is poorly chosen.
