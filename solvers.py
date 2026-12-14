import sympy as sp
import numpy as np
from collections.abc import Sequence
# ============================================================
# 1. RESULTS
# ============================================================
class SolverResult:
    def __init__(self, method, value, converged, iterations, history, message):
        self.method = method
        self.value = value
        self.converged = converged
        self.iterations = iterations
        self.history = history
        self.message = message
    @property
    def values(self):
        """Return value normalized as a list for uniform multi-value handling."""
        if isinstance(self.value, np.ndarray):
            return self.value.tolist()
        if isinstance(self.value, Sequence) and not isinstance(self.value, (str, bytes)):
            return list(self.value)
        return [self.value]
    def to_dataframe(self):
        import pandas as pd

        return pd.DataFrame(self.history)

    def to_table(self, style="grid"):
        from tabulate import tabulate

        return tabulate(self.history, headers="keys", tablefmt=style, showindex=False)
# ============================================================
# 2. VALIDATION
# ============================================================
def prepare_linear(A, b, x0):
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)

    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise ValueError("A must be a square matrix.")

    n = A.shape[0]

    if n == 0 or b.shape != (n,):
        raise ValueError("Invalid dimensions for A or b.")

    if not np.all(np.isfinite(A)) or not np.all(np.isfinite(b)):
        raise ValueError("Inputs must contain finite values.")

    if np.any(np.diag(A) == 0):
        raise ValueError("Diagonal elements cannot be zero.")

    if x0 is None:
        x0 = np.zeros(n)
    else:
        x0 = np.array(x0, dtype=float)

    if x0.shape != (n,) or not np.all(np.isfinite(x0)):
        raise ValueError("Invalid initial guess.")

    return A, b, x0
def prepare_root(func, a, b):

    a = float(a)
    b = float(b)

    if not np.isfinite(a) or not np.isfinite(b):
        raise ValueError("Interval endpoints must be finite.")

    if a >= b:
        raise ValueError("a must be smaller than b.")

    try:
        f_a = func(a)
        f_b = func(b)
    except (ArithmeticError, FloatingPointError, ValueError, TypeError) as exc:
        raise ValueError(
            f"Cannot evaluate f at the interval endpoints: {exc}") from exc

    if not np.isfinite(f_a) or not np.isfinite(f_b):
        raise ValueError("Function values must be finite.")

    # Check if either endpoint is already a root
    if f_a == 0:
        return a, b, a

    if f_b == 0:
        return a, b, b

    # Check whether the interval brackets a root
    if np.sign(f_a) == np.sign(f_b):
        raise ValueError(
            "f(a) and f(b) must have opposite signs."
        )

    return a, b, None
# ============================================================
# 3. GENERAL ITERATION FUNCTION
# ============================================================
def run_iterations(method, x0, step_function, tol, max_iterations):
    x = x0.copy()
    history = []

    history.append({"Iteration": 0, "Value": x.copy(), "Absolute Error": "-", "Relative Error (%)": "-",})

    for k in range(1, max_iterations + 1):
        x_old = x.copy()
        with np.errstate(divide="raise", invalid="raise", over="raise"):
            try:
                x = step_function(x_old)

                if not np.all(np.isfinite(x)):
                    raise FloatingPointError("Non-finite result.")
            except (ArithmeticError, FloatingPointError) as e:
                return SolverResult(method, x_old, False, k - 1, history, f"Numerical error: {e}")

        abs_error = np.linalg.norm(x - x_old, ord=np.inf)

        denominator = np.linalg.norm(x, ord=np.inf)

        rel_error = (
            abs_error / denominator * 100 if denominator != 0 else "-")

        history.append({"Iteration": k, "Value": x.copy(), "Absolute Error": abs_error, "Relative Error (%)": rel_error,})

        if abs_error <= tol:
            return SolverResult(method, x, True, k, history, "Convergence achieved.")

    return SolverResult(method, x, False, max_iterations, history, "Maximum iterations reached.")

def run_root_iterations(method, func, step_function, values, tol, max_iterations):
    history = []

    values = np.array(values, dtype=float)
    if not np.all(np.isfinite(values)):
        raise ValueError("Initial values must be finite.")

    if method == "bisection":
        try:
            a, b, x = step_function(func, values[0], values[1])
        except (ArithmeticError, FloatingPointError, ValueError, TypeError) as exc:
            return SolverResult(method, values, False, 0, history,
                                f"Numerical error: {exc}")
        history.append({"Iteration": 0, "a": a, "b": b, 'Midpoint (x)': x, 'f(x)': func(x) , "Absolute Error": "-", "Relative Error (%)": "-",})

        for k in range(1, max_iterations + 1):
            x_old = x

            with np.errstate(divide="raise", invalid="raise", over="raise"):
                try:
                    a, b, x = step_function(func, a, b)
                    if func(x) == 0:
                        history.append({"Iteration": k, "a": a, "b": b,"Midpoint (x)": x, "f(x)": 0, "Absolute Error": 0, "Relative Error (%)": 0})

                        return SolverResult(method, x, True, k, history, "Exact root found.")
                except (ArithmeticError, FloatingPointError) as e:
                    return SolverResult(method, x_old, False, k - 1, history, f"Numerical error: {e}")
    
            abs_err = abs(x - x_old)
            rel_err = round(abs(abs_err / x) * 100, 2) if x != 0 else "-"   

            history.append({"Iteration": k, "a": a, "b": b, 'Midpoint (x)': x, 'f(x)': func(x) , "Absolute Error": abs_err, "Relative Error (%)": rel_err,})

            if abs_err <= tol:
                return SolverResult(method, x, True, k, history, "Convergence achieved.")
        return SolverResult(method, x, False, max_iterations, history, "Maximum iterations reached.")
    if method == "newton":
        x = values
        history.append({"Iteration": 0, "x": values, "Absolute Error": "-", "Relative Error (%)": "-",})

        for k in range(1, max_iterations + 1):
            x_old = x
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                try:
                    x = step_function(func, x)
                    if not np.isfinite(x):
                        raise FloatingPointError("Non-finite result.")
                except (ArithmeticError, FloatingPointError) as e:
                    return SolverResult(method, x_old, False, k - 1, history, f"Numerical error: {e}")
    
            abs_err = abs(x - x_old)
            rel_err = round(abs(abs_err / x) * 100, 2) if x != 0 else "-"
            history.append({"Iteration": k, "x": x, "Absolute Error": abs_err, "Relative Error (%)": rel_err,})

            if abs_err <= tol:
                return SolverResult(method, x, True, k, history, "Convergence achieved.")
        return SolverResult(method, x, False, max_iterations, history, "Maximum iterations reached.")
    if method == "secant":
        x0, x1 = values[0], values[1]
        history.append({"Iteration": 0, "x0": x0, "x1": x1, "Absolute Error": "-", "Relative Error (%)": "-",})

        for k in range(1, max_iterations + 1):
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                try:
                    x_new = step_function(func, x0, x1)
                except (ArithmeticError, FloatingPointError) as e:
                    return SolverResult(method, [x0, x1], False, k - 1, history, f"Numerical error: {e}")
    
            abs_err = abs(x_new - x1)
            rel_err = round(abs(abs_err / x1) * 100, 2) if x1 != 0 else "-"   
            x0 = x1
            x1 = x_new
            history.append({"Iteration": k, "x0": x0, "x1": x1, "Absolute Error": abs_err, "Relative Error (%)": rel_err,})

            if abs_err <= tol:
                return SolverResult(method, [x0, x1], True, k, history, "Convergence achieved.")
        return SolverResult(method, [x0, x1], False, max_iterations, history, "Maximum iterations reached.")
    if method == "modified_secant":
        x, delta = values[0], values[1]
        history.append({"Iteration": 0, "x": x, "Absolute Error": "-", "Relative Error (%)": "-",})

        for k in range(1, max_iterations + 1):
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                try:
                    x_new = step_function(func, x, delta)
                except (ArithmeticError, FloatingPointError) as e:
                    return SolverResult(method, x, False, k - 1, history, f"Numerical error: {e}")
    
            abs_err = abs(x_new - x)
            rel_err = round(abs(abs_err / x) * 100, 2) if x != 0 else "-"   
            x = x_new
            history.append({"Iteration": k, "x": x, "Absolute Error": abs_err, "Relative Error (%)": rel_err,})

            if abs_err <= tol:
                return SolverResult(method, [x, delta], True, k, history, "Convergence achieved.")
        return SolverResult(method, [x, delta], False, max_iterations, history, "Maximum iterations reached.")
    return SolverResult(method, values, False, 0, history, "Unknown method.")
# ============================================================
# 4. ITERATIVE METHODS
# ============================================================
def jacobi_step(A, b, x):
    return (b - (A @ x - np.diag(A) * x)) / np.diag(A)
def gauss_seidel_step(A, b, x):
    x_new = x.copy()
    for i in range(len(b)):
        lower = np.dot(A[i, :i], x_new[:i])
        upper = np.dot(A[i, i+1:], x[i+1:])
        x_new[i] = (b[i] - lower - upper) / A[i, i]
    return x_new
def bisection_step(func, a, b):
    c = (a + b) / 2.0
    f_c = func(c)
    f_a = func(a)
    if f_c == 0:
        return c, c, c
    if np.sign(f_a) != np.sign(f_c):
        b = c
    else:
        a = c
    return a, b, c
def newton_step(func, x0):
    x = sp.Symbol('x')
    df_expr = sp.diff(func(x), x)
    if df_expr.has(sp.Derivative):
        raise FloatingPointError(
            "Newton-Raphson requires a differentiable expression; "
            "the symbolic derivative could not be computed.")
    try:
        df = sp.lambdify(x, df_expr)   # -> callable function for Newton-Raphson
    except Exception as exc:
        raise FloatingPointError(
            f"Newton-Raphson could not build the derivative: {exc}") from exc
    return x0 - (func(x0)/ df(x0))
def secant_step(func, x0, x1):
    return x1 - (func(x1) * ((x0-x1) / (func(x0) - func(x1))))
def modified_secant_step(func, x, delta=1e-6):
    return x - ((delta * x * func(x)) / (func(x + delta * x) - func(x)))
# ============================================================
# 5. SOLVER CLASS
# ============================================================
# for jacobi and gauss  
class LinearSolver:
    def __init__(self, tol=1e-3, max_iterations=100):
        if not np.isfinite(tol) or tol <= 0:
            raise ValueError("Tolerance must be positive.")
        if (
            isinstance(max_iterations, bool)
            or not isinstance(max_iterations, int)
            or max_iterations < 1
        ):
            raise ValueError("Invalid maximum iterations.")

        self.tol = tol
        self.max_iterations = max_iterations

    def _solve(self, A, b, x0, method, step_function):
        A, b, x0 = prepare_linear(A, b, x0)
        return run_iterations(method, x0, lambda x: step_function(A, b, x), self.tol, self.max_iterations)

    def jacobi(self, A, b, x0=None):
        return self._solve(A, b, x0, "Jacobi", jacobi_step)

    def gauss_seidel(self, A, b, x0=None):
        return self._solve(A, b, x0, "Gauss-Seidel", gauss_seidel_step)
# for bisection fn
class RootSolver:
    def __init__(self, tol=1e-3, max_iterations=100):
        if not np.isfinite(tol) or tol <= 0:
            raise ValueError("Tolerance must be positive.")
        if (
            isinstance(max_iterations, bool)
            or not isinstance(max_iterations, int)
            or max_iterations < 1
        ):
            raise ValueError("Invalid maximum iterations.")
        self.tol = tol
        self.max_iterations = max_iterations
    def _solve(self, func, values, method, step_function):
        values = np.array(values, dtype=float)
        if not np.all(np.isfinite(values)):
            raise ValueError("Initial values must be finite.")

        if method == "bisection":
            if values.shape != (2,):
                raise ValueError("Bisection requires two interval endpoints.")
            a, b, endpoint_root = prepare_root(func, values[0], values[1])

            if endpoint_root is not None:
                return SolverResult(method, endpoint_root, True, 0, [], "Root found at interval endpoint.")

            return run_root_iterations(method, func, step_function, values, self.tol, self.max_iterations)

        elif method == "newton":
            if values.shape != ():
                raise ValueError("Newton-Raphson requires one initial guess.")

            return run_root_iterations(method, func, step_function, values, self.tol, self.max_iterations)

        elif method == "secant":
            if values.shape != (2,):
                raise ValueError("Secant requires two initial guesses.")

            return run_root_iterations(method, func, step_function, values, self.tol, self.max_iterations)
        elif method == "modified_secant":
            if values.shape != (2,):
                raise ValueError("Secant requires at least a point and a delta if you want.")
            return run_root_iterations(method, func, step_function, values, self.tol, self.max_iterations)
    def bisection(self, func, a, b):
        return self._solve(func, [a, b], "bisection", bisection_step)
    def newton_raphson(self, func, x):
        return self._solve(func, x, "newton", newton_step)
    def secant(self,func, x0, x1):
        return self._solve(func, [x0, x1], 'secant', secant_step)
    def modified_secant(self, func, x, delta=1e-6):
        return self._solve(func, [x, delta], "modified_secant", modified_secant_step)

# ============================================================
# 7. GUI HELPERS (additive -- solver logic above is unchanged)
# ============================================================
def make_function(expr, var):
    """Build a callable f(v) from a SymPy expression.

    - For symbolic input (used by newton_step's symbolic differentiation)
      it returns a SymPy object.
    - For numeric input it returns a fast lambdified float result.
    - Out-of-domain / complex / non-finite evaluations raise
      ``FloatingPointError`` so the iteration loops can report a clear
      numerical error instead of silently returning NaN or a complex value.
    """
    numeric = sp.lambdify(var, expr, "numpy")

    def f(v):
        if isinstance(v, sp.Basic):
            return expr.subs(var, v)
        try:
            with np.errstate(divide="raise", invalid="raise", over="raise"):
                result = numeric(v)
        except (ArithmeticError, FloatingPointError, ValueError, TypeError) as exc:
            raise FloatingPointError(
                f"f({v!r}) could not be evaluated: {exc}") from exc

        array = np.asarray(result)
        if np.iscomplexobj(array):
            if np.max(np.abs(array.imag)) > 1e-12:
                raise FloatingPointError(
                    f"f({v!r}) is not real-valued (complex result).")
            array = array.real
        array = np.asarray(array, dtype=float)
        if not np.all(np.isfinite(array)):
            raise FloatingPointError(f"f({v!r}) is not finite.")
        return float(array)

    return f


def extract_root(result):
    """Best scalar root estimate from a RootSolver result.

    Secant and modified-secant results store extra data in ``value``
    (e.g. ``[x, delta]``), so the final estimate is read from the last
    history row instead.
    """
    if result.history:
        last = result.history[-1]
        for key in ("Midpoint (x)", "x1", "x"):
            if key in last:
                return float(last[key])
    value = result.value
    if isinstance(value, np.ndarray):
        return float(value.flat[0])
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return float(value[0])
    return float(value)


if __name__ == "__main__":
    solver = RootSolver(tol=1e-10, max_iterations=100)
    f = lambda x: x**3 - x - 2
    for r in (solver.bisection(f, 1, 2),
              solver.newton_raphson(f, 1.0),
              solver.secant(f, 0.0, 2.0),
              solver.modified_secant(f, -3.0, 0.05)):
        print(f"{r.method:>18}: root={extract_root(r):<20} converged={r.converged} iters={r.iterations}")
