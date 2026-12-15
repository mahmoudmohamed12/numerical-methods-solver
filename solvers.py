import numpy as np
import sympy as sp


class SolverResult:
    def __init__(self, method, value, converged, iterations, history, message):
        self.method = method
        self.value = value
        self.converged = converged
        self.iterations = iterations
        self.history = history
        self.message = message


# ----------------------------
# Validation helpers
# ----------------------------
def prepare_linear(A, b, x0):
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)

    if A.shape[0] != A.shape[1]:
        raise ValueError("A must be a square matrix.")
    n = A.shape[0]
    if b.shape != (n,):
        raise ValueError("b must have the same size as A.")
    if np.any(np.diag(A) == 0):
        raise ValueError("Diagonal elements cannot be zero.")

    if x0 is None:
        x0 = np.zeros(n)
    else:
        x0 = np.array(x0, dtype=float)
        if x0.shape != (n,):
            raise ValueError("x0 must have the same size as b.")
    return A, b, x0


def prepare_root(func, a, b):
    a = float(a)
    b = float(b)
    if a >= b:
        raise ValueError("a must be smaller than b.")

    f_a = func(a)
    f_b = func(b)
    if f_a == 0:
        return a, b, a
    if f_b == 0:
        return a, b, b
    if np.sign(f_a) == np.sign(f_b):
        raise ValueError("f(a) and f(b) must have opposite signs.")
    return a, b, None


# ----------------------------
# Iteration engines
# ----------------------------
def run_iterations(method, x0, step_function, tol, max_iterations):
    x = np.array(x0, dtype=float).copy()
    history = [{"Iteration": 0, "Value": x.copy(), "Absolute Error": "-", "Relative Error (%)": "-"}]

    for k in range(1, max_iterations + 1):
        x_old = x.copy()
        try:
            x = np.array(step_function(x_old), dtype=float)
        except Exception as e:
            return SolverResult(method, x_old, False, k - 1, history, f"Numerical error: {e}")

        abs_error = np.max(np.abs(x - x_old))
        denom = np.max(np.abs(x))
        rel_error = (abs_error / denom * 100) if denom != 0 else "-"
        history.append({"Iteration": k, "Value": x.copy(), "Absolute Error": abs_error, "Relative Error (%)": rel_error})

        if abs_error <= tol:
            return SolverResult(method, x, True, k, history, "Convergence achieved.")

    return SolverResult(method, x, False, max_iterations, history, "Maximum iterations reached.")


def run_root_iterations(method, func, step_function, values, tol, max_iterations):
    history = []

    if method == "bisection":
        a, b = float(values[0]), float(values[1])
        # Initial midpoint
        a, b, x = step_function(func, a, b)
        history.append({"Iteration": 0, "a": a, "b": b, "Midpoint (x)": x, "f(x)": func(x), "Absolute Error": "-", "Relative Error (%)": "-"})

        for k in range(1, max_iterations + 1):
            x_old = x
            try:
                a, b, x = step_function(func, a, b)
                fx = func(x)
                if fx == 0:
                    history.append({"Iteration": k, "a": a, "b": b, "Midpoint (x)": x, "f(x)": 0.0, "Absolute Error": 0.0, "Relative Error (%)": 0.0})
                    return SolverResult(method, x, True, k, history, "Exact root found.")
            except Exception as e:
                return SolverResult(method, x_old, False, k - 1, history, f"Numerical error: {e}")

            abs_err = abs(x - x_old)
            rel_err = abs(abs_err / x) * 100 if x != 0 else "-"
            history.append({"Iteration": k, "a": a, "b": b, "Midpoint (x)": x, "f(x)": fx, "Absolute Error": abs_err, "Relative Error (%)": rel_err})
            if abs_err <= tol:
                return SolverResult(method, x, True, k, history, "Convergence achieved.")
        return SolverResult(method, x, False, max_iterations, history, "Maximum iterations reached.")

    if method == "newton":
        x = float(values)
        history.append({"Iteration": 0, "x": x, "Absolute Error": "-", "Relative Error (%)": "-"})
        for k in range(1, max_iterations + 1):
            x_old = x
            try:
                x = float(step_function(func, x))
            except Exception as e:
                return SolverResult(method, x_old, False, k - 1, history, f"Numerical error: {e}")
            abs_err = abs(x - x_old)
            rel_err = abs(abs_err / x) * 100 if x != 0 else "-"
            history.append({"Iteration": k, "x": x, "Absolute Error": abs_err, "Relative Error (%)": rel_err})
            if abs_err <= tol:
                return SolverResult(method, x, True, k, history, "Convergence achieved.")
        return SolverResult(method, x, False, max_iterations, history, "Maximum iterations reached.")

    if method == "secant":
        x0, x1 = float(values[0]), float(values[1])
        history.append({"Iteration": 0, "x0": x0, "x1": x1, "Absolute Error": "-", "Relative Error (%)": "-"})
        for k in range(1, max_iterations + 1):
            try:
                x_new = float(step_function(func, x0, x1))
            except Exception as e:
                return SolverResult(method, x1, False, k - 1, history, f"Numerical error: {e}")
            abs_err = abs(x_new - x1)
            rel_err = abs(abs_err / x1) * 100 if x1 != 0 else "-"
            x0, x1 = x1, x_new
            history.append({"Iteration": k, "x0": x0, "x1": x1, "Absolute Error": abs_err, "Relative Error (%)": rel_err})
            if abs_err <= tol:
                return SolverResult(method, x1, True, k, history, "Convergence achieved.")
        return SolverResult(method, x1, False, max_iterations, history, "Maximum iterations reached.")

    if method == "modified_secant":
        x, delta = float(values[0]), float(values[1])
        history.append({"Iteration": 0, "x": x, "Absolute Error": "-", "Relative Error (%)": "-"})
        for k in range(1, max_iterations + 1):
            x_old = x
            try:
                x = float(step_function(func, x, delta))
            except Exception as e:
                return SolverResult(method, x_old, False, k - 1, history, f"Numerical error: {e}")
            abs_err = abs(x - x_old)
            rel_err = abs(abs_err / x) * 100 if x != 0 else "-"
            history.append({"Iteration": k, "x": x, "Absolute Error": abs_err, "Relative Error (%)": rel_err})
            if abs_err <= tol:
                return SolverResult(method, x, True, k, history, "Convergence achieved.")
        return SolverResult(method, x, False, max_iterations, history, "Maximum iterations reached.")

    return SolverResult(method, values, False, 0, history, "Unknown method.")


# ----------------------------
# Step functions
# ----------------------------
def jacobi_step(A, b, x):
    D = np.diag(A)
    return (b - (A @ x - D * x)) / D


def gauss_seidel_step(A, b, x):
    x_new = x.copy()
    for i in range(len(b)):
        s1 = np.dot(A[i, :i], x_new[:i])
        s2 = np.dot(A[i, i + 1:], x[i + 1:])
        x_new[i] = (b[i] - s1 - s2) / A[i, i]
    return x_new


def bisection_step(func, a, b):
    c = (a + b) / 2.0
    f_a, f_c = func(a), func(c)
    if f_c == 0:
        return c, c, c
    if np.sign(f_a) != np.sign(f_c):
        b = c
    else:
        a = c
    return a, b, c


def newton_step(func, x0):
    x = sp.Symbol("x")
    df_expr = sp.diff(func(x), x)
    df = sp.lambdify(x, df_expr, "numpy")
    fx = func(x0)
    dfx = df(x0)
    if dfx == 0:
        raise ZeroDivisionError("Derivative is zero.")
    return x0 - fx / dfx


def secant_step(func, x0, x1):
    f0, f1 = func(x0), func(x1)
    denom = f0 - f1
    if denom == 0:
        raise ZeroDivisionError("Division by zero in secant step.")
    return x1 - f1 * ((x0 - x1) / denom)


def modified_secant_step(func, x, delta=1e-6):
    fx = func(x)
    denom = func(x + delta * x) - fx
    if denom == 0:
        raise ZeroDivisionError("Division by zero in modified secant step.")
    return x - (delta * x * fx) / denom


# ----------------------------
# Solver classes
# ----------------------------
class LinearSolver:
    def __init__(self, tol=1e-3, max_iterations=100):
        self.tol = tol
        self.max_iterations = max_iterations

    def _solve(self, A, b, x0, method, step_function):
        A, b, x0 = prepare_linear(A, b, x0)

        def step(x):
            return step_function(A, b, x)

        return run_iterations(method, x0, step, self.tol, self.max_iterations)

    def jacobi(self, A, b, x0=None):
        return self._solve(A, b, x0, "Jacobi", jacobi_step)

    def gauss_seidel(self, A, b, x0=None):
        return self._solve(A, b, x0, "Gauss-Seidel", gauss_seidel_step)


class RootSolver:
    def __init__(self, tol=1e-3, max_iterations=100):
        self.tol = tol
        self.max_iterations = max_iterations

    def bisection(self, func, a, b):
        a, b, endpoint_root = prepare_root(func, a, b)
        if endpoint_root is not None:
            return SolverResult("bisection", endpoint_root, True, 0, [], "Root found at interval endpoint.")
        return run_root_iterations("bisection", func, bisection_step, [a, b], self.tol, self.max_iterations)

    def newton_raphson(self, func, x):
        return run_root_iterations("newton", func, newton_step, x, self.tol, self.max_iterations)

    def secant(self, func, x0, x1):
        return run_root_iterations("secant", func, secant_step, [x0, x1], self.tol, self.max_iterations)

    def modified_secant(self, func, x, delta=1e-6):
        return run_root_iterations("modified_secant", func, modified_secant_step, [x, delta], self.tol, self.max_iterations)


# ----------------------------
# GUI helpers
# ----------------------------
def make_function(expr, var):
    """Return f(v) that evaluates the SymPy expression for numeric or symbolic v."""
    numeric = sp.lambdify(var, expr, "numpy")

    def f(v):
        if isinstance(v, sp.Basic):
            return expr.subs(var, v)
        result = numeric(v)
        if isinstance(result, complex):
            if abs(result.imag) > 1e-12:
                raise ValueError("Result is complex.")
            result = result.real
        return float(result)

    return f


def extract_root(result):
    """Get the final root estimate from a root result."""
    if result.history:
        last = result.history[-1]
        for key in ("Midpoint (x)", "x1", "x"):
            if key in last:
                return float(last[key])
    value = result.value
    if isinstance(value, (list, tuple, np.ndarray)):
        return float(np.asarray(value).flat[0])
    return float(value)
