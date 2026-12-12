"""Automated tests for mathematical expression parsing and solver integration.

Run from the project root with either:

    python -m unittest discover -s tests -v
    python -m pytest tests -q

The tests only depend on sympy/numpy/pandas/tabulate (not PySide6), because the
parser and solvers are intentionally GUI-independent.
"""

import math
import unittest

import sympy as sp

from expression import ExpressionError, parse_expression
from solvers import RootSolver, extract_root, make_function


def build(text):
    """Parse *text* and return ``(callable, sympy_expression)``."""
    expr, symbol = parse_expression(text)
    return make_function(expr, symbol), expr


def value(text, x=0.0):
    f, _ = build(text)
    return f(x)


class ParseBasics(unittest.TestCase):
    def assertParses(self, text):
        expr, symbol = parse_expression(text)
        self.assertIsInstance(expr, sp.Basic)
        return expr

    def test_constants(self):
        self.assertAlmostEqual(value("pi"), math.pi, places=12)
        self.assertAlmostEqual(value("e"), math.e, places=12)
        self.assertAlmostEqual(value("E"), math.e, places=12)
        self.assertAlmostEqual(value("2e"), 2 * math.e, places=12)

    def test_operator_forms(self):
        self.assertEqual(self.assertParses("x^2"), self.assertParses("x**2"))
        self.assertAlmostEqual(value("x^2", 5), 25.0)
        self.assertAlmostEqual(value("x**2", 5), 25.0)

    def test_nested_and_parentheses(self):
        self.assertAlmostEqual(value("(x+1)*(x-1)", 3), 8.0)
        self.assertAlmostEqual(value("((x+1))*((x-1))", 3), 8.0)

    def test_unary_and_negative(self):
        self.assertAlmostEqual(value("-x^2", 3), -9.0)
        self.assertAlmostEqual(value("2*-3"), -6.0)
        self.assertAlmostEqual(value("(-x)^2", 3), 9.0)

    def test_scientific_and_decimal(self):
        self.assertAlmostEqual(value("1e-3"), 0.001)
        self.assertAlmostEqual(value("2.5e2"), 250.0)
        self.assertAlmostEqual(value("0.5x", 4), 2.0)
        self.assertAlmostEqual(value("0.25*x", 8), 2.0)

    def test_implicit_multiplication(self):
        self.assertAlmostEqual(value("2x", 3), 6.0)
        self.assertAlmostEqual(value("2x + 3", 2), 7.0)
        self.assertAlmostEqual(value("2(x+1)", 3), 8.0)
        self.assertAlmostEqual(value("(x+1)(x-1)", 3), 8.0)
        self.assertAlmostEqual(value("2x^2", 3), 18.0)
        self.assertAlmostEqual(value("2sin(x)", 0), 0.0)

    def test_precedence(self):
        self.assertAlmostEqual(value("2+3*4"), 14.0)
        self.assertAlmostEqual(value("2+2^3"), 10.0)
        self.assertAlmostEqual(value("2^3^2"), 512.0)
        self.assertAlmostEqual(value("1+2*3^2"), 19.0)
        self.assertAlmostEqual(value("x+2*3", 1), 7.0)


class Functions(unittest.TestCase):
    def test_logs_and_exponential(self):
        self.assertAlmostEqual(value("ln(e)"), 1.0, places=12)
        self.assertAlmostEqual(value("ln(exp(2))"), 2.0, places=12)
        self.assertAlmostEqual(value("log(100)"), 2.0, places=12)
        self.assertAlmostEqual(value("log10(100)"), 2.0, places=12)
        self.assertAlmostEqual(value("log10(1000)"), 3.0, places=12)
        self.assertAlmostEqual(value("log2(8)"), 3.0, places=12)
        self.assertAlmostEqual(value("exp(0)"), 1.0, places=12)

    def test_trig_uses_radians(self):
        self.assertAlmostEqual(value("sin(pi/2)"), 1.0, places=12)
        self.assertAlmostEqual(value("cos(0)"), 1.0, places=12)
        self.assertAlmostEqual(value("tan(pi/4)"), 1.0, places=12)
        self.assertAlmostEqual(value("sin(pi)"), 0.0, places=12)
        self.assertAlmostEqual(value("asin(1)"), math.pi / 2, places=12)
        self.assertAlmostEqual(value("acos(1)"), 0.0, places=12)
        self.assertAlmostEqual(value("atan(1)"), math.pi / 4, places=12)

    def test_roots_abs_and_hyperbolic(self):
        self.assertAlmostEqual(value("sqrt(25)"), 5.0, places=12)
        self.assertAlmostEqual(value("abs(-5)"), 5.0, places=12)
        self.assertAlmostEqual(value("sqrt(abs(-16))"), 4.0, places=12)
        self.assertAlmostEqual(value("sinh(0)"), 0.0, places=12)
        self.assertAlmostEqual(value("cosh(0)"), 1.0, places=12)
        self.assertAlmostEqual(value("tanh(0)"), 0.0, places=12)

    def test_combined_identity(self):
        self.assertAlmostEqual(value("sin(x)^2 + cos(x)^2", 1.3), 1.0, places=10)

    def test_absolute_value_negative_input(self):
        self.assertAlmostEqual(value("ln(abs(x))", -1), 0.0, places=12)

    def test_composition(self):
        self.assertAlmostEqual(value("sqrt(exp(2*ln(3)))"), 3.0, places=10)


class ValidationErrors(unittest.TestCase):
    def assertRejected(self, text):
        with self.assertRaises(ExpressionError):
            parse_expression(text)

    def test_empty(self):
        self.assertRejected("")
        self.assertRejected("   ")

    def test_unknown_names(self):
        self.assertRejected("foo(x)")
        self.assertRejected("xx(x)")       # must not silently become x*x
        self.assertRejected("x + y")
        self.assertRejected("__import__('os')")
        self.assertRejected("x.__class__")
        self.assertRejected("x[0]")

    def test_case_sensitive(self):
        self.assertRejected("SIN(x)")
        self.assertRejected("Log(10)")
        self.assertRejected("SQRT(4)")

    def test_malformed(self):
        self.assertRejected("(x+1")
        self.assertRejected("sin(x")
        self.assertRejected("x + $")
        self.assertRejected("x @ 2")
        self.assertRejected("x // 2")

    def test_non_expression_payloads(self):
        self.assertRejected("'abc'")
        self.assertRejected("1, 2")
        self.assertRejected("sin")

    def test_constant_domain_errors(self):
        for text in ["ln(0)", "ln(-1)", "sqrt(-4)", "1/0",
                     "tan(pi/2)", "asin(2)", "log(-1)"]:
            with self.subTest(text=text):
                self.assertRejected(text)

    def test_domain_errors_at_evaluation(self):
        for text, x in [("ln(x)", -1.0), ("sqrt(x)", -4.0),
                        ("1/x", 0.0), ("asin(x)", 2.0),
                        ("exp(x)", 1000.0)]:
            with self.subTest(text=text, x=x):
                f, _ = build(text)
                with self.assertRaises(FloatingPointError):
                    f(x)


class SolverIntegration(unittest.TestCase):
    def setUp(self):
        self.solver = RootSolver(tol=1e-10, max_iterations=200)

    def assertRoot(self, result, expected, tol=1e-6):
        self.assertTrue(result.converged, result.message)
        self.assertLess(abs(extract_root(result) - expected), tol)

    def test_bisection_polynomial(self):
        f, _ = build("x^2 - 4")
        self.assertRoot(self.solver.bisection(f, 0, 3), 2.0)

    def test_bisection_implicit(self):
        f, _ = build("2x - 4")
        self.assertRoot(self.solver.bisection(f, 0, 5), 2.0)

    def test_bisection_logarithm(self):
        f, _ = build("log(x) - 1")      # base-10 log
        self.assertRoot(self.solver.bisection(f, 1, 20), 10.0)

    def test_bisection_sqrt(self):
        f, _ = build("sqrt(x) - 2")
        self.assertRoot(self.solver.bisection(f, 0, 5), 4.0)

    def test_newton_polynomial(self):
        f, _ = build("x^3 - x - 2")
        self.assertRoot(self.solver.newton_raphson(f, 1.5), 1.5213797068045676)

    def test_newton_exponential_constant_e(self):
        f, _ = build("e^x - 2")
        self.assertRoot(self.solver.newton_raphson(f, 1.0), math.log(2))

    def test_newton_base10_log(self):
        f, _ = build("log(x) - 1")
        self.assertRoot(self.solver.newton_raphson(f, 5.0), 10.0)

    def test_secant(self):
        f, _ = build("cos(x) - x")
        self.assertRoot(self.solver.secant(f, 0.0, 1.0), 0.7390851332151607)

    def test_modified_secant(self):
        f, _ = build("cos(x) - x")
        self.assertRoot(self.solver.modified_secant(f, 0.5, 1e-4),
                        0.7390851332151607)

    def test_nested_expression_with_newton(self):
        f, _ = build("sqrt(x^2 + 1) - 2")
        self.assertRoot(self.solver.newton_raphson(f, 1.5), math.sqrt(3.0))

    def test_domain_failure_is_reported_not_silent(self):
        f, _ = build("sqrt(x) - 2")
        with self.assertRaises(ValueError):
            self.solver.bisection(f, -5, -1)

    def test_pole_does_not_fake_a_root(self):
        f, _ = build("1/x")
        result = self.solver.bisection(f, -1, 1)
        self.assertFalse(result.converged)
        self.assertIn("Numerical error", result.message)

    def test_newton_out_of_domain_reports_failure(self):
        f, _ = build("sqrt(x)")
        result = self.solver.newton_raphson(f, -1.0)
        self.assertFalse(result.converged)
        self.assertIn("Numerical error", result.message)

    def test_newton_nondifferentiable_reports_failure(self):
        f, _ = build("ln(abs(x))")
        result = self.solver.newton_raphson(f, 0.5)
        self.assertFalse(result.converged)
        self.assertIn("differentiable", result.message)


if __name__ == "__main__":
    unittest.main(verbosity=2)
