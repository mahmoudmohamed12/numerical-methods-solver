# Numerical Methods Solver

A Python-based numerical methods toolkit implemented in a Jupyter notebook. It provides structured implementations of iterative linear-system solvers and root-finding algorithms with per-iteration convergence tracking, error analysis, and tabular/DataFrame result export.

## Overview

The project is organized around two solver classes:

- `LinearSolver` for iterative solution of linear systems.
- `RootSolver` for finding roots of nonlinear equations.

Both solvers validate their inputs, enforce a configurable tolerance and iteration limit, record iteration history, and return a `SolverResult` object. Results include the computed value, convergence status, iteration count, a status message, and a history that can be exported as a pandas `DataFrame` or a formatted `tabulate` table.

## Implemented Methods

### Linear systems

- Jacobi iteration
- Gauss-Seidel iteration

### Root finding

- Bisection
- Newton-Raphson (with symbolic differentiation via SymPy)
- Secant
- Modified Secant

## Features

- Input validation for matrix/vector dimensions, finite values, zero diagonals, intervals, and initial guesses.
- Configurable tolerance and maximum iteration count.
- Per-iteration absolute and relative error tracking.
- Structured `SolverResult` with `to_dataframe()` and `to_table()` helpers.
- Numerical error handling for division by zero, invalid operations, overflow, and non-finite results.
- Clear separation between iteration drivers, method steps, and solver interfaces.

## Project Structure

```text
.
├── math3.ipynb       # Main notebook containing the implementation and example
├── requirements.txt  # Python dependencies
├── README.md         # Project documentation
└── .gitignore        # Files and folders excluded from version control
```

## Requirements

- Python 3.13 or later is recommended. The notebook metadata was created with Python 3.13.15.
- Dependencies are listed in `requirements.txt`: NumPy, pandas, SymPy, tabulate, and Jupyter.

### Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

## Running the Project

Launch Jupyter and open the notebook:

```powershell
jupyter notebook math3.ipynb
```

or:

```powershell
jupyter lab math3.ipynb
```

Run all cells from top to bottom. The notebook's example section runs automatically when the implementation cells have been executed.

## Usage Example

The classes are defined inside `math3.ipynb`. After running the implementation cells, the example can be used as follows:

```python
solver = RootSolver(tol=1e-10, max_iterations=100)

f = lambda x: x**3 - x - 2
result = solver.modified_secant(f, -3, 0.05)

print("Root:", result.value)
print("Converged:", result.converged)
print("Iterations:", result.iterations)
print(result.to_table())
```

For a linear system:

```python
A = [
    [10, -2, -1, -1],
    [-2, 10, -1, -1],
    [-1, -1, 10, -2],
    [-1, -1, -2, 10],
]
b = [3, 15, 27, -9]
x0 = [0, 0, 0, 0]

solver = LinearSolver(tol=1e-6, max_iterations=50)
result = solver.jacobi(A, b, x0=x0)
print(result.to_table())
```

## Methodology

### Iterative linear solvers

For a system `Ax = b`, both methods update an approximate solution vector until the infinity norm of the change between successive iterations is at most the specified tolerance.

- **Jacobi** computes each updated component using only values from the previous iteration.
- **Gauss-Seidel** computes each updated component using the most recently updated values available.

### Root-finding methods

- **Bisection** repeatedly halves a bracketing interval `[a, b]` where `f(a)` and `f(b)` have opposite signs.
- **Newton-Raphson** uses `x_{n+1} = x_n - f(x_n) / f'(x_n)`, with the derivative obtained symbolically through SymPy.
- **Secant** uses two initial guesses and approximates the derivative from the secant line.
- **Modified Secant** uses a single point plus a perturbation factor to approximate the derivative.

The root solvers stop when the absolute change between successive approximations is at most the specified tolerance. The linear solvers use the infinity norm of the update as the stopping criterion. Relative error is reported as a percentage where applicable.

## Example Result

The included example solves:

```text
f(x) = x^3 - x - 2 = 0
```

using the modified secant method with:

- Initial value: `x = -3`
- Perturbation: `delta = 0.05`
- Tolerance: `1e-10`
- Maximum iterations: `100`

Observed output from the notebook:

```text
Method: modified_secant
Converged: True
Iterations: 15
Message: Convergence achieved.
Approximate root: 1.5213797068055315
Final absolute error: 1.6233014932254264e-11
```

## Data and References

No external datasets, model weights, or large files are used in this project. All examples operate on functions and small matrices defined directly in the notebook.

General background references for the implemented methods:

- Burden, R. L., and Faires, J. D. *Numerical Analysis*.
- Chapra, S. C., and Canale, R. P. *Numerical Methods for Engineers*.

## Scope and Limitations

This is an educational, notebook-based implementation. It does not currently provide a command-line interface, packaging, automated tests, or direct solvers. The Newton-Raphson implementation depends on SymPy for symbolic differentiation.

## License

No license file is included in this repository. All rights are reserved by the author. Reuse, modification, or redistribution is not granted without explicit permission.

## Author

- GitHub: [@mahmoudmohamed12](https://github.com/mahmoudmohamed12)
