# Viva Questions & Technical Discussion Guide

This file consolidates viva-style questions/answers and the technical discussion guide for the current GUI (no plotting).

## Part 1 — Viva Q&A

# Technical Viva Questions & Answers (>=100)

> Answers are based on the **actual codebase** where the question refers to the project. Supplementary theory answers are labeled clearly. Symbols use plain text/math words where needed.

---

## A. Numerical Methods Theory (definitions, formulas, conditions)

1. **Q:** What is a numerical method?  
   **A:** A procedure to obtain approximate solutions to mathematical problems (equations, systems, integrals, etc.) using arithmetic/algorithmic steps, often iteratively, when analytic solutions are hard or impossible.

2. **Q:** What is absolute error?  
   **A:** Commonly \( |x_{true}-x_{approx}| \). In this project, “absolute error” in histories often means successive-step error like \( |x_k-x_{k-1}| \) (scalars) or \( \|x_k-x_{k-1}\|_\infty \) (vectors), not true error to unknown exact solution unless stated.

3. **Q:** What is relative error (%) in this project’s reports?  
   **A:** For linear: \( 100*\|\Delta x\|_\infty/\|x_k\|_\infty \) if denominator nonzero else `"-"`. For root methods: often \( 100*|\Delta x|/|x_k| \) rounded in some cases (Bisection/Newton/Modified Secant style) or based on \( x_1 \) for Secant, shown as `"-"` if denominator zero.

4. **Q:** Why use successive error instead of residual stopping here?  
   **A:** The implemented drivers (`run_iterations`, `run_root_iterations`) stop on \( \|\Delta x\|\le tol \) (or method-specific \( |\Delta x|\le tol \)). Residuals like \( \|Ax-b\| \) or \( |f(x)| \) are not the primary stop test in that logic (Bisection history may show `f(x)` for inspection only).

5. **Q:** What is tolerance `tol` in code?  
   **A:** Positive finite threshold: iteration stops when successive absolute error <= `tol` (after validation `tol>0` and finite in solvers).

6. **Q:** What is `max_iterations`?  
   **A:** Positive integer cap; if not reached by convergence, result is not converged with message like `"Maximum iterations reached."`.

7. **Q:** State the Bisection update rule.  
   **A:** \( c=(a+b)/2 \). If \( f(c)==0 \) (exact check in code paths) treat as root; if \( \operatorname{sign}(f(a))!=\operatorname{sign}(f(c)) \) set \( b=c \) else \( a=c \).

8. **Q:** What precondition does `prepare_root` enforce?  
   **A:** Finite `a<b`, evaluable finite `f(a),f(b)`, opposite signs unless an endpoint is exactly a root; otherwise raises `ValueError`.

9. **Q:** State Newton–Raphson formula.  
   **A:** \( x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)} \).

10. **Q:** How is \( f' \) computed in this project?  
    **A:** Symbolically with SymPy `sp.diff` on the parsed expression in `newton_step`, then `sp.lambdify` to a numeric function (rebuilt each call in current implementation).

11. **Q:** State Secant formula (implemented form idea).  
    **A:** \( x_{new}=x_1-f(x_1)\frac{x_0-x_1}{f(x_0)-f(x_1)} \), then update pair \((x_0,x_1)\leftarrow(x_1,x_{new})\).

12. **Q:** State Modified Secant formula.  
    **A:** \( x_{k+1}=x_k-\frac{\delta x_k f(x_k)}{f(x_k+\delta x_k)-f(x_k)} \).

13. **Q:** Why is Modified Secant risky if `x==0`?  
    **A:** Perturbation becomes \( \delta*0=0 \), denominator \( f(x)-f(x)=0 \) (in effect) causing numerical failure.

14. **Q:** Jacobi formula (component form).  
    **A:** \( x_i^{(k+1)}=\frac{b_i-\sum_{j\neq i}a_{ij}x_j^{(k)}}{a_{ii}} \).

15. **Q:** Gauss–Seidel formula (component form).  
    **A:** \( x_i^{(k+1)}=\frac{b_i-\sum_{j<i}a_{ij}x_j^{(k+1)}-\sum_{j>i}a_{ij}x_j^{(k)}}{a_{ii}} \).

16. **Q:** What norm is used for linear stopping?  
    **A:** Infinity norm \( \|\cdot\|_\infty \) (`np.linalg.norm(..., ord=np.inf)`).

17. **Q:** What does `prepare_linear` reject?  
    **A:** Non-square/non-2D `A`, dimension mismatches, non-finite values, any zero diagonal, invalid/non-finite `x0`.

18. **Q:** Does the project check diagonal dominance for Jacobi/Gauss–Seidel?  
    **A:** No. Not implemented.

19. **Q:** What is bracketing in root finding?  
    **A:** Having an interval \([a,b]\) where the function changes sign (under continuity assumptions) indicating a root lies between them (Bisection uses this).

20. **Q:** Why can Newton–Raphson fail?  
    **A:** Poor initial guess, \( f'(x_k)=0 \) or near zero, non-differentiable behavior in practice, derivative cannot be formed symbolically as expected (`Derivative` remains) causing `FloatingPointError`, or function evaluation issues in `make_function`.

## B. Algorithm comparisons

21. **Q:** Bisection vs Newton–Raphson — when prefer Bisection?  
    **A:** When you have a valid bracket and want robustness without derivatives, accepting slower convergence.

22. **Q:** Newton vs Secant — trade-off?  
    **A:** Newton can be faster (quadratic) if derivative is good and start is close but needs \( f' \); Secant needs no derivative but two guesses and is superlinear typically.

23. **Q:** Why might Gauss–Seidel beat Jacobi?  
    **A:** Uses updated components immediately, often fewer iterations when convergent; both unproven here without checks.

24. **Q:** What is the main risk of Secant?  
    **A:** Division by \( f(x_0)-f(x_1)\approx 0 \) or divergence with bad guesses.

25. **Q:** Why is stopping tolerance necessary?  
    **A:** Iterations are infinite in theory; we need a practical threshold on successive change (and to limit work). Floating point limits ultimate accuracy.

## C. Python fundamentals & terminology

26. **Q:** What does `self` mean in a class method?  
    **A:** The instance of the class the method is called on (convention name). In `SolverResult.__init__(self, ...)`, `self` receives the new object.

27. **Q:** What does `super()` do?  
    **A:** Calls a method from a parent class. Example: `super().__init__(parent)` in Qt widget subclasses initializes the base widget.

28. **Q:** What is `__init__`?  
    **A:** Constructor method called after object creation to initialize state.

29. **Q:** What is `@property` used for in `SolverResult`?  
    **A:** Makes `values` accessible as an attribute (`result.values`) while computing/normalizing it dynamically.

30. **Q:** What is a lambda in this project?  
    **A:** Anonymous function, e.g. `lambda r: fmt_number(extract_root(r))` passed to `comparison.load_results`.

31. **Q:** Explain `try/except` in `prepare_root`.  
    **A:** Wraps `func(a), func(b)` evaluation; catches `ArithmeticError,FloatingPointError,ValueError,TypeError` and raises `ValueError` with context message.

32. **Q:** What does `raise` do?  
    **A:** Throws an exception, e.g. `raise ExpressionError("...")`.

33. **Q:** Difference between `return` and printing?  
    **A:** `return` gives a value to the caller; printing writes to output. Solvers return `SolverResult` objects, not just prints (demo in `__main__` prints).

34. **Q:** What is `*args/**kwargs` (general)?  
    **A:** `*args` gathers extra positional arguments into a tuple; `**kwargs` gathers extra keyword arguments into a dict. (Not heavily used here but common interview term.)

35. **Q:** What is a list comprehension example in this repo?  
    **A:** `[f"A{j + 1}" for j in range(n)]` in `LinearSystemsPage._rebuild_table`.

36. **Q:** What is `None` used for?  
    **A:** Absence of value, e.g. default `x0=None` in `LinearSolver.jacobi`, `base=None` in `_log`.

37. **Q:** Mutable vs immutable — example?  
    **A:** NumPy arrays/lists are mutable in practice; tuples/strings/floats immutable. Code often copies with `x.copy()` to avoid mutating inputs unexpectedly.

38. **Q:** What does `isinstance(x, (str, bytes))` mean?  
    **A:** True if `x` is an instance of `str` or of `bytes`.

39. **Q:** What is `__name__ == "__main__"` for?  
    **A:** Ensures demo/test-run blocks execute only when the file is run directly.

40. **Q:** What is a module vs a package here?  
    **A:** `solvers.py`, `expression.py` are modules; `gui/` is a package directory containing `__init__.py` and other modules.

## D. Libraries used (what/why)

41. **Q:** Why NumPy?  
    **A:** Fast array operations, `linalg.norm`, finite checks, `errstate`, vectorized Jacobi form.

42. **Q:** Why SymPy?  
    **A:** Symbolic parsing/differentiation (`sp.diff`) for Newton, symbolic substitution in `make_function` branch.

43. **Q:** Are pandas/tabulate required?  
    **A:** No. `SolverResult.to_dataframe()` and `to_table()` import them lazily only when those optional helpers are called.

44. **Q:** Why PySide6?  
    **A:** GUI framework (widgets, layouts, signals/slots) for desktop app.

45. **Q:** How are results presented without plots?
    **A:** The GUI shows a comparison table and an iteration-history table; plotting/Matplotlib was removed to keep the app lightweight.

46. **Q:** What does `np.errstate` do?  
    **A:** Temporarily sets floating-point error handling (here raise on divide/invalid/over) so issues become exceptions caught by the code.

47. **Q:** What does `sp.lambdify` do?  
    **A:** Converts a SymPy expression into a callable (here using NumPy backend) for numeric evaluation.

48. **Q:** What does `tokenize.generate_tokens` do in `expression.py`?  
    **A:** Tokenizes the input string to validate names/operators before parsing.

49. **Q:** Why restrict `local_dict` in `parse_expr`?  
    **A:** To allow only whitelisted functions/constants/variable and block arbitrary names/objects (security + controlled math set).

50. **Q:** What is `QApplication` responsible for?  
    **A:** Manages Qt application lifecycle, event loop, global settings/style; one per GUI app.

## E. `expression.py` deep dive

51. **Q:** What exception type does `parse_expression` raise?  
    **A:** `ExpressionError` (subclass of `ValueError`) for user/input errors.

52. **Q:** What does `_validate_tokens` reject?  
    **A:** Unknown `NAME`s not in allowed set, disallowed `OP`s, `STRING` tokens, stray `ERRORTOKEN` characters, and reports malformed via caught `TokenError/SyntaxError`.

53. **Q:** Why does it allow `^`?  
    **A:** `convert_xor` in transformations converts XOR token handling in context of parsing to exponentiation behavior as intended by SymPy’s parser transformations used here.

54. **Q:** What happens if user enters `x + y`?  
    **A:** After tokenization `y` is a `NAME` not in `{x,pi,e,E,...functions}` -> `ExpressionError("Unknown function or variable: 'y'...")`.

55. **Q:** What happens if expression has no `x` like `"5+5"`?  
    **A:** Parsed as constant expression; `_check_constant_is_real` evaluates it numerically and requires finite real (so `10` is fine). `ln(-1)` would fail the real/finite/imag checks.

56. **Q:** Why `abs(imag) > 1e-12` rejected?  
    **A:** Non-trivial imaginary part means not a real-valued result in practice for this app’s domain rules (treated as complex-valued error).

57. **Q:** What is `implicit_multiplication_application` for?  
    **A:** Allows forms like `2x`, `2(x+1)`, `(x+1)(x-1)` to be interpreted as multiplication.

## F. `solvers.py` deep dive

58. **Q:** What does `SolverResult.values` return?  
    **A:** Normalized list: NumPy array -> `tolist()`, non-string/bytes `Sequence` -> `list(...)`, else `[value]`.

59. **Q:** What does `to_dataframe` do?  
    **A:** Returns `pd.DataFrame(self.history)`.

60. **Q:** Why does `prepare_linear` forbid zero diagonal?  
    **A:** Jacobi/Gauss–Seidel divide by `A[i,i]`; zero would cause division issues (and code rejects early).

61. **Q:** In `run_iterations`, what is `abs_error` for linear?  
    **A:** `np.linalg.norm(x-x_old, ord=np.inf)`.

62. **Q:** What message means arithmetic failure during iteration?  
    **A:** `"Numerical error: ..."` (from caught exceptions).

63. **Q:** In Bisection, what does `bisection_step` return?  
    **A:** `(a,b,c)`. If `f(c)==0` returns `(c,c,c)` (both ends set to c in that branch).

64. **Q:** Why does `newton_step` check for `sp.Derivative` in `df_expr`?  
    **A:** Means SymPy could not compute a closed derivative expression in the expected form -> signals non-differentiable/unhandled case, raises `FloatingPointError`.

65. **Q:** What does `make_function` do if given a SymPy `Basic`?  
    **A:** Returns `expr.subs(var, v)` (symbolic substitution path).

66. **Q:** What does `make_function` do for numeric input?  
    **A:** Lambdifies with NumPy, evaluates under `np.errstate`, converts complex tiny imag to real if |imag|<=1e-12 else error, requires finite, returns Python float.

67. **Q:** How does `extract_root` choose the value?  
    **A:** First checks last history row for keys `"Midpoint (x)"`, `"x1"`, `"x"` in order; if none uses `result.value` (converted appropriately).

68. **Q:** What does `RootSolver._solve` do for Bisection when endpoint is root?  
    **A:** Calls `prepare_root`; if `endpoint_root` not None returns converged `SolverResult` with that value and message `"Root found at interval endpoint."`.

69. **Q:** Why does `LinearSolver.__init__` reject `bool` for `max_iterations`?  
    **A:** Because in Python `bool` is subclass of `int`; code explicitly rejects `isinstance(max_iterations,bool)` to avoid surprises.

70. **Q:** What happens in Gauss–Seidel step implementation?  
    **A:** Copies `x` to `x_new`, loops i: `lower = dot(A[i,:i], x_new[:i])`, `upper = dot(A[i,i+1:], x[i+1:])`, sets `x_new[i]=(b[i]-lower-upper)/A[i,i]`.

## G. GUI (`main.py`, `gui/*`)

71. **Q:** What does `main.py` do before importing `gui`?  
    **A:** Inserts the script’s directory into `sys.path` so the `gui` package is importable.

72. **Q:** Why `QApplication(sys.argv)`?  
    **A:** Initializes the Qt application with command-line arguments; required before widgets.

73. **Q:** What is `APP_STYLESHEET`?  
    **A:** A QSS string defined in `gui/main_window.py` applied via `app.setStyleSheet(...)` for global styling.

74. **Q:** What is `MainWindow`’s layout structure?  
    **A:** Central widget with horizontal layout: sidebar widget + vertical divider line + `QStackedWidget` (stretch 1).

75. **Q:** How does page switching work?  
    **A:** Nav buttons call `_switch_page(index)` which sets each button’s checked state and calls `stack.setCurrentIndex(index)`.

76. **Q:** What widgets are in `RootFindingPage` inputs?  
    **A:** `QLineEdit` for `f(x)`, `QDoubleSpinBox` for tolerance, `QSpinBox` for max iterations, checkboxes + labeled spin rows per method, `QPushButton` Solve.

77. **Q:** What function object does `RootFindingPage.solve()` build?  
    **A:** It builds `f = make_function(expr,x)`, a numeric/symbolic-aware wrapper used by the root solvers.

78. **Q:** What does `HistoryViewer` do when loading results?  
    **A:** Blocks combo signals, fills method names, restores signals, shows first history table (or clears if empty).

    **A:** From checked method initial values plus extracted roots of current results, with padding based on span.

80. **Q:** What reusable widgets display results?
    **A:** `ComparisonTable` (summary) and `HistoryViewer` (method selector + iteration table).

81. **Q:** In `LinearSystemsPage`, what do table columns represent?  
    **A:** `A1..An` are matrix A columns entries per row context? Actually headers are `A1..An, b, x0` and for each row i the code reads `A[i][j]` from columns j<n, `b[i]` from column n, `x0[i]` from column n+1 (so columns are A’s columns 1..n plus b plus x0).

82. **Q:** What happens on invalid cell input in linear system?  
    **A:** `_read_system` raises `ValueError` with message about empty/invalid/non-finite cell; `solve()` shows a warning dialog.

83. **Q:** What signal connects Solve buttons to logic?  
    **A:** `clicked` signal connected to `solve()` methods.

84. **Q:** Why `blockSignals(True)` in `HistoryViewer.load_results`?  
    **A:** To avoid triggering `currentIndexChanged` handler while repopulating the combo.

85. **Q:** What does `QMessageBox.warning` do?  
    **A:** Shows a modal warning dialog with title and message text.

## H. Testing & running

86. **Q:** How to run root demo without GUI?  
    **A:** `python solvers.py` (runs `__main__` block).

87. **Q:** How to run expression/solver tests?  
    **A:** `python -m unittest discover -s tests -v` or `pytest tests -q` (per test file docstring).

88. **Q:** What does `tests/test_expression.py` test?  
    **A:** Parsing basics, functions/log/trig behavior, validation errors, and root solver integration including domain/failure cases.

89. **Q:** Why might tests fail in a fresh venv?  
    **A:** Missing dependencies (`PySide6`, `numpy`, `sympy`) not installed.

90. **Q:** What is `requirements.txt` for?  
    **A:** Runtime packages for this GUI version: `PySide6`, `numpy`, `sympy`.

## I. Edge cases & debugging questions (harder)

91. **Q:** What happens if you pass `tol <= 0` to `LinearSolver`?  
    **A:** `ValueError("Tolerance must be positive.")`.

92. **Q:** What happens if `max_iterations` is `True` (bool) to solver constructors?  
    **A:** Rejected (`ValueError("Invalid maximum iterations.")`) because code checks `isinstance(..., bool)` then int/type rules.

93. **Q:** What if `f` returns complex with large imaginary part in `make_function`?  
    **A:** Raises `FloatingPointError("f(...) is not real-valued (complex result).")`.

94. **Q:** What if Newton’s derivative lambdify fails?  
    **A:** `newton_step` catches Exception and raises `FloatingPointError("Newton-Raphson could not build the derivative: ...")`.

95. **Q:** What if Bisection gets a pole-like behavior causing non-finite `f` during iteration?  
    **A:** Driver catches arithmetic/FP issues and returns non-converged `SolverResult` with `"Numerical error: ..."`. (Also `prepare_root` checks finiteness of endpoint evaluations.)

96. **Q:** Why might `extract_root` fall back to `result.value`?  
    **A:** If history is empty or lacks expected keys (`Midpoint (x)`, `x1`, `x`), it converts `value` to float by type.

97. **Q:** What is the difference between `ExpressionError` and `ValueError` from solvers?  
    **A:** `ExpressionError` is the custom parsing error from `expression.py`; solvers raise `ValueError` for invalid numeric/system inputs (e.g. bad bracket, bad matrix shape) in many validation paths.

98. **Q:** If a user enters `log(100)` in this project, what base is it?  
    **A:** Base 10 by project convention (`_log` defaults to base 10; docstrings say “log is base 10”).

99. **Q:** Are angles in degrees or radians?  
    **A:** Radians (stated in `expression.py` docstring and project docs).

100. **Q:** Can `gauss_seidel_step` be called directly? What does it assume?  
     **A:** Yes, it takes `(A,b,x)`, assumes `A,b,x` are compatible NumPy arrays/values as used; it does not perform the same validations as `prepare_linear` (validation is done in `LinearSolver._solve`).

101. **Q:** What does `run_root_iterations` return for unknown method?  
     **A:** `SolverResult(method, values, False, 0, history, "Unknown method.")`.

102. **Q:** Why does `Modified Secant` store `[x, delta]` in some result values?  
     **A:** Because both the current point context and `delta` are relevant; code returns `[x,delta]` in convergence/max-iter branches in that implementation.

103. **Q:** What is the role of `gui/pages.py` importing `from expression import parse_expression`?  
     **A:** Root page parses user-entered `f(x)` strings into SymPy expressions before building callables for solvers.

104. **Q:** How does the app show which methods converged?  
     **A:** `ComparisonTable` sets the “Converged” cell text and colors it green/red based on `result.converged`.

105. **Q:** What happens if all selected root methods fail with exceptions?  
     **A:** Errors are collected and shown in a warning dialog; if no successful results, the result tables are not updated because the code returns early when `_results` is empty.

---

## Part 2 — Technical Discussion Guide

# TECHNICAL DISCUSSION GUIDE (Numerical Computation Layer)

This guide is for defending the **mathematical and programming logic** of the implemented numerical computation layer (solvers + expression parsing). It excludes GUI behavior except where not possible? No: “Explicitly exclude GUI files.” So all discussion here is about `solvers.py`, `expression.py`, tests related to them, and how to run them.

---

## A. Project Overview

### What problem does the project solve?
- Solve **nonlinear equations** `f(x)=0` in one variable using numerical root-finding methods.
- Solve **linear systems** `A x = b` using iterative stationary methods.
- Provide structured outputs: iteration history, convergence flags, error metrics, and human-readable messages (via `SolverResult`).

### Why are numerical methods necessary?
- Many equations/systems have no convenient closed-form solution or are impractical to solve analytically.
- Numerical methods produce approximate solutions to a specified tolerance (`tol`) within iteration limits (`max_iterations`), with traceable iteration steps.

### What are the main categories of implemented methods?
1. **Root finding (bracketing/open methods)**: Bisection, Newton–Raphson, Secant, Modified Secant (`RootSolver`).
2. **Iterative linear solvers**: Jacobi, Gauss–Seidel (`LinearSolver`).

---

## B. Mathematical Foundations

For each implemented algorithm below: objective, governing equation/form, step-by-step algorithm, convergence/stopping, pros/cons, failure cases. (All from current code behavior.)

### 1) Bisection (`RootSolver.bisection`, `bisection_step`, `prepare_root`)

1. **Mathematical objective**: Find a root of continuous `f(x)=0` in an interval `[a,b]` where `f(a)` and `f(b)` have opposite signs (bracketing).
2. **Governing equation/form**:
   - Midpoint: `c = (a+b)/2`
   - Sign test:
     - if `f(c)==0`: root is `c`
     - if `sign(f(a)) != sign(f(c))`: set `b = c`
     - else: set `a = c`
3. **Step-by-step algorithm (code flow)**:
   - `RootSolver.bisection(func,a,b)` calls `_solve` with `values=[a,b]`, method `"bisection"`, step `bisection_step`.
   - `_solve` validates finite values, requires shape `(2,)`, calls `prepare_root(func,a,b)`.
   - `prepare_root`: checks finite `a<b`, evaluates `f(a),f(b)` (wraps eval errors as `ValueError`), checks finiteness, if endpoint gives `f==0` returns that endpoint as `endpoint_root` (immediate success in `_solve` with message `"Root found at interval endpoint."`), if same sign raises `ValueError("f(a) and f(b) must have opposite signs.")`.
   - If no immediate endpoint root, `run_root_iterations` runs:
     - Iteration 0: records `a,b, Midpoint (x)=x, f(x)=func(x)`, errors `"-"`.
     - Each iteration: calls `step_function(func,a,b) -> (a,b,x)`. If `func(x)==0` (checked in loop) records exact root row and returns converged `"Exact root found."` with abs/rel error 0.
     - Computes `abs_err = |x - x_old|`, `rel_err = round(|abs_err/x|*100,2)` if `x!=0` else `"-"`, appends history, stops if `abs_err <= tol` with `"Convergence achieved."`.
     - After max iterations returns non-converged `"Maximum iterations reached."`.
4. **Convergence conditions**: Theoretically convergent for continuous `f` with sign change on the initial bracket (under ideal arithmetic). Practically depends on finite precision and the stopping rule (successive midpoint error).
5. **Stopping criteria**:
   - Successive midpoint absolute error `|x_k - x_{k-1}| <= tol` (in loop), OR
   - Exact endpoint/root found (`f==0` checks), OR
   - Max iterations reached.
6. **Advantages**:
   - Robust if a valid bracket exists and function is well-behaved.
   - Does not require derivatives.
7. **Disadvantages**:
   - Requires an initial bracket with sign change.
   - Typically slower convergence than Newton/Secant in many smooth cases.
   - Uses `f(c)==0` float equality in step/loop checks (exact equality on floats is fragile).
8. **Potential failure cases**:
   - No sign change / invalid bracket -> `ValueError` from `prepare_root`.
   - Function evaluates to non-finite or raises during evaluation -> wrapped as `ValueError` (prepare) or `Numerical error` (runtime in loop).
   - Multiple roots/behavior inside interval not validated beyond sign change.
   - Slow convergence if tolerance is very strict relative to bracket reduction needs.

### 2) Newton–Raphson (`RootSolver.newton_raphson`, `newton_step`)

1. **Mathematical objective**: Find root of differentiable `f(x)=0` using tangent-line iteration.
2. **Governing equation**: `x_{k+1} = x_k - f(x_k) / f'(x_k)`.
3. **Formula used**: same as above; `f'(x)` computed symbolically via SymPy `sp.diff` of the parsed expression.
4. **Step-by-step algorithm**:
   - `newton_raphson(func,x0)` calls `_solve` with `values = array(x0)`, requires scalar shape `()`, method `"newton"`, step `newton_step`.
   - `run_root_iterations` (newton branch): history starts at iter 0 with `x = values`. Each iteration computes `x = step_function(func,x_old)` under guarded FP errors.
   - `newton_step`: builds `x_sym = Symbol('x')`, sets `df_expr = sp.diff(func(x_sym), x_sym)`. If `df_expr.has(sp.Derivative)` raises `FloatingPointError`. Tries `sp.lambdify(x_sym, df_expr)` else raises `FloatingPointError`. Returns `x0 - (func(x0)/df(x0))` (note: `func` is the numeric wrapper from `make_function` in normal use).
   - On `ArithmeticError/FloatingPointError` in iteration, returns non-converged `"Numerical error: ..."`.
   - Error: `abs_err = |x-x_old|`, `rel_err = round(|abs_err/x|*100,2)` if `x!=0` else `"-"`. Stops if `abs_err <= tol`.
5. **Convergence conditions**: Typically quadratic convergence near a simple root if started close enough and `f'(root)!=0` and `f` sufficiently smooth. No global convergence guarantee from this implementation.
6. **Stopping criteria**: `|x_k-x_{k-1}| <= tol` or max iterations or numerical error.
7. **Advantages**: Fast (quadratic) near root under good conditions; only needs one initial guess.
8. **Disadvantages**: Requires differentiability; derivative via symbolic diff of parsed expression (can be costly/restrictive); sensitive to initial guess; fails if derivative zero or near-zero causes issues.
9. **Potential failure cases**:
   - `f'(x_k)=0` -> division issues -> `Numerical error`.
   - Derivative cannot be computed symbolically as a plain expression (`has Derivative`) -> `FloatingPointError` from `newton_step` message indicates non-differentiable/symbolic derivative failure.
   - `make_function` may raise `FloatingPointError` for domain/non-finite/complex-eval issues -> reported as numerical error.
   - Divergence/oscillation possible with poor initial guess.

### 3) Secant (`RootSolver.secant`, `secant_step`)

1. **Mathematical objective**: Root finding without computing derivative explicitly, using two points.
2. **Governing equation/form**: `x_{k+1} = x_k - f(x_k) * (x_{k-1}-x_k) / (f(x_{k-1})-f(x_k))` (as implemented: `x1 - f(x1)*((x0-x1)/(f(x0)-f(x1)))` with update `x0<-x1, x1<-x_new`).
3. **Step-by-step algorithm**:
   - Requires two initial guesses `values=[x0,x1]` (shape `(2,)`).
   - History iter 0 records `x0,x1`, errors `"-"`.
   - Each iteration: compute `x_new = step_function(func,x0,x1)` guarded; on error return non-converged with last pair context in message path uses `[x0,x1]` as value in error return (see code). `abs_err = |x_new-x1|`, `rel_err = round(|abs_err/x1|*100,2)` if `x1!=0` else `"-"`. Update `x0=x1; x1=x_new`, append row.
   - Stop if `abs_err <= tol` -> converged `"Convergence achieved."`, value returned as `[x0,x1]` (after update) in that result. Max iter -> `value=[x0,x1]`, message `"Maximum iterations reached."`.
4. **Convergence conditions**: Superlinear under typical smooth conditions near a simple root (order ~1.618), no derivative needed. Sensitive to initial guesses and to `f(x0)-f(x1)` near zero.
5. **Stopping criteria**: `|x_{new}-x1| <= tol` (successive step between latest pair endpoint logic as coded).
6. **Advantages**: No derivative required; often faster than bisection.
7. **Disadvantages**: Can diverge; needs two guesses; division by `f(x0)-f(x1)` risky if nearly equal.
8. **Potential failure cases**: `f(x0)==f(x1)` -> division by zero (`Numerical error`). Poor initial guesses -> divergence. Domain/non-finite evaluations -> numerical error.

### 4) Modified Secant (`RootSolver.modified_secant`, `modified_secant_step`)

1. **Mathematical objective**: Approximate derivative using a small relative perturbation from current point.
2. **Governing equation/form**: `x_{k+1} = x_k - (delta * x_k * f(x_k)) / (f(x_k + delta*x_k) - f(x_k))`.
3. **Step-by-step algorithm**:
   - `_solve` requires `values` shape `(2,)` passed as `[x, delta]` (method validates length 2). `run_root_iterations` sets `x, delta = values[0], values[1]`, history iter 0 has `x`, errors `"-"`.
   - Each iteration computes `x_new = step_function(func,x,delta)`, `abs_err = |x_new-x|`, `rel_err = round(|abs_err/x|*100,2)` if `x!=0` else `"-"`, sets `x = x_new`, appends row.
   - On convergence returns `SolverResult(..., value=[x, delta], ..., "Convergence achieved.")`. On numerical error returns `value=x` (scalar) in that error path (see code). On max iter returns `value=[x, delta]`.
4. **Convergence conditions**: Depends on choice of `delta` and function smoothness; can behave like secant/Newton approximations in some regimes but no strong guarantee stated in code.
5. **Stopping criteria**: `|x_k-x_{k-1}| <= tol`.
6. **Advantages**: Only one “main” point tracked in iteration state besides fixed `delta`; no symbolic derivative needed.
7. **Disadvantages**: Choice of `delta` affects accuracy/stability; if `x==0` the perturbation formula uses `delta*x` (so perturbation becomes 0) — can be problematic.
8. **Potential failure cases**: Denominator `f(x+delta*x)-f(x)` near zero -> division issues. If `x==0`, perturbation is zero => step becomes ill-defined in effect (code will compute with `delta*x==0`). Domain issues in `f(x+delta*x)`. Numerical error reported via `SolverResult.message`.

### 5) Jacobi (`LinearSolver.jacobi`, `jacobi_step`)

1. **Mathematical objective**: Iteratively solve `A x = b` by updating all components using values from previous iteration.
2. **Governing equation/form**: `x_i^{(k+1)} = (b_i - sum_{j!=i} a_{ij} x_j^{(k)}) / a_{ii}`. Implemented as ` (b - (A@x - diag(A)*x)) / diag(A)`.
3. **Step-by-step algorithm**:
   - `prepare_linear` validates square `A`, shapes, finite values, all diagonal != 0, sets `x0` to zeros if None.
   - `run_iterations`: iter 0 records `x0`, errors `"-"`. Each step computes `x_new = jacobi_step(A,b,x_old)`, checks all finite; on error returns non-converged `"Numerical error: ..."`.
   - `abs_error = ||x_new-x_old||_∞`, `rel_error = 100*abs_error/||x_new||_∞` if `||x_new||_∞!=0` else `"-"`. Stop if `abs_error <= tol`.
4. **Convergence conditions**: No guarantee in code. Sufficient conditions (theory) include strict/irreducible diagonal dominance or spectral radius of iteration matrix < 1; none are checked here.
5. **Stopping criteria**: `||x^{(k+1)}-x^{(k)}||_∞ <= tol` or max iterations.
6. **Advantages**: Simple; iterations are parallelizable in principle.
7. **Disadvantages**: Often slower than Gauss–Seidel; may diverge for some systems.
8. **Potential failure cases**: Zero diagonal rejected early. Divergence or slow convergence. Non-finite results -> numerical error return.

### 6) Gauss–Seidel (`LinearSolver.gauss_seidel`, `gauss_seidel_step`)

1. **Mathematical objective**: Iteratively solve `A x = b` using newest available components within the same iteration.
2. **Governing equation/form**: `x_i^{(k+1)} = (b_i - sum_{j<i} a_{ij} x_j^{(k+1)} - sum_{j>i} a_{ij} x_j^{(k)}) / a_{ii}`.
3. **Step-by-step algorithm**:
   - Same preparation/driver as Jacobi (`run_iterations`), different step function.
   - `gauss_seidel_step`: copies `x` to `x_new`, loops `i` over rows: computes `lower = sum_{j<i} A[i,j]*x_new[j]`, `upper = sum_{j>i} A[i,j]*x[j]`, sets `x_new[i] = (b[i]-lower-upper)/A[i,i]`.
4. **Convergence conditions**: No checks in code. Often converges faster than Jacobi when it converges; conditions similar in spirit (diagonal dominance helps) but not enforced.
5. **Stopping criteria**: same as Jacobi: infinity-norm of successive difference <= tol.
6. **Advantages**: Typically faster convergence than Jacobi for many problems; uses updated values immediately.
7. **Disadvantages**: Sequential by component (harder to parallelize than Jacobi); still no convergence guarantee checked.
8. **Potential failure cases**: same as Jacobi (zero diagonal rejected, divergence, non-finite results).

---

## C. Code Understanding (important numerical functions)

### `expression.parse_expression(text, variable="x")` (`expression.py`)
- **What it does**: Validates and parses a math string into a SymPy expression restricted to allowed names/functions/constants for variable `x`.
- **Why it exists**: Prevent unsafe/ambiguous parsing and provide user-friendly errors instead of raw SymPy/parser exceptions.
- **Inputs/outputs**: `text` (str), optional `variable` -> returns `(expr, symbol)`. Raises `ExpressionError`.
- **Important implementation lines (conceptual)**:
  - Token validation loop rejects unknown `NAME`s not in `_ALLOWED_NAMES`, disallowed `OP`s, `STRING` tokens, and stray error tokens.
  - Builds `local_dict` from `_FUNCTIONS`, `_CONSTANTS`, sets `local_dict[variable]=symbol`.
  - Calls `parse_expr(..., transformations=_TRANSFORMATIONS, evaluate=True)`.
  - Rejects extra free symbols; if no symbols, calls `_check_constant_is_real` (evaluates via `sp.N`, requires finite real).
- **Relation to math/formulas**: Ensures the symbolic `f(x)` used by Newton’s differentiation and by `make_function` is constructed from a controlled set of operations/functions (affects what derivatives/values are possible).
- **Why these decisions**: Restrict namespace to avoid code execution risks; use SymPy parser+transformations for correctness (implicit mult, `^`) rather than manual fragile parsing.

### `solvers.make_function(expr, var)` (`solvers.py`)
- **What it does**: Returns a callable `f(v)` usable by numeric routines; supports symbolic substitution if `v` is a SymPy `Basic` (used by `newton_step`).
- **Why it exists**: Bridge between SymPy expression and numeric evaluation + special handling for Newton’s symbolic derivative path.
- **Inputs/outputs**: `expr` (SymPy expr), `var` (Symbol) -> callable. Numeric path returns Python `float` (or raises `FloatingPointError`).
- **Important lines**:
  - `numeric = sp.lambdify(var, expr, "numpy")`.
  - If `isinstance(v, sp.Basic): return expr.subs(var,v)`.
  - Evaluates under `np.errstate(divide/invalid/over='raise')`, catches errors -> `FloatingPointError`.
  - Complex handling: if imag max > 1e-12 raise; else take real, convert to float array, require all finite.
- **Relation to formulas**: Provides `f(x_k)` values (and symbolic form) needed by all root methods.
- **Decisions**: Treat tiny imaginary parts as numerical noise threshold (1e-12); enforce finite reals for numeric use.

### `solvers.prepare_root(func, a, b)` (`solvers.py`)
- **What it does**: Validates bracket endpoints and bracketing condition for bisection.
- **Why it exists**: Fail fast with clear errors before iteration; detect endpoint roots.
- **Inputs/outputs**: returns `(a,b,endpoint_root)` or raises `ValueError`.
- **Important lines**: converts to float, checks finiteness and `a<b`, evaluates `f(a),f(b)` inside try/except converting common errors to `ValueError`, checks finiteness, returns endpoint if exactly zero, requires opposite signs else raises.
- **Relation**: Implements the bracketing precondition `f(a)f(b)<0` (opposite signs) required by bisection theory.

### `solvers.run_root_iterations(...)` (`solvers.py`)
- **What it does**: Central driver for root method iterations, history, error computation, stopping, and exception mapping.
- **Why it exists**: Avoid duplicating loop logic across methods; standardize `SolverResult` outputs.
- **Inputs/outputs**: returns `SolverResult`. Behavior depends on `method`.
- **Important lines**: method branches (`bisection`, `newton`, `secant`, `modified_secant`), guarded calls with `np.errstate(...,'raise')`, error handling catching `ArithmeticError/FloatingPointError` -> non-converged results with `"Numerical error: ..."`.
- **Relation**: Implements stopping tests `|Δx| <= tol` (and method-specific absolute/relative error definitions as coded).

### `solvers.run_iterations(...)` (`solvers.py`)
- **What it does**: Driver for linear iterative methods (Jacobi/Gauss–Seidel) with infinity-norm successive error.
- **Important lines**: init history iter 0, loop with guarded step, `abs_error = np.linalg.norm(x-x_old, ord=np.inf)`, relative uses `||x||_∞`.
- **Relation**: Implements the stopping rule based on successive iterate difference in ∞-norm.

### `solvers.LinearSolver._solve / prepare_linear` (`solvers.py`)
- **What it does**: Validates linear system inputs then runs iterative solver.
- **Key checks**: square `A`, `b` length matches, finite, no zero diagonal, valid `x0` (or default zeros).
- **Why**: Prevent invalid math operations (e.g. division by zero on diagonal) and shape errors.

### `solvers.RootSolver._solve` (`solvers.py`)
- **What it does**: Validates root method inputs, handles bisection endpoint-root shortcut, dispatches to `run_root_iterations`.
- **Key checks**: finite `values`, shape constraints per method, `prepare_root` for bisection.

### `solvers.newton_step` (`solvers.py`)
- **What it does**: Computes one Newton update using symbolic derivative of the parsed expression.
- **Important lines**: `sp.diff(func(x),x)`, checks for remaining `Derivative`, `sp.lambdify` with error wrapping, returns `x0 - func(x0)/df(x0)`.
- **Relation**: Direct implementation of Newton formula with `f'` from symbolic calculus.

---

## D. Important Concepts to Understand (relevant to this implementation)

- **Absolute and relative error (as implemented)**:
  - Linear: absolute = `||x_k-x_{k-1}||_∞`, relative (%) = `100*absolute/||x_k||_∞` if `||x_k||_∞!=0` else `"-"`.
  - Root: absolute = `|x_k-x_{k-1}|` (scalar methods in drivers), relative (%) computed per method variant in code (some use `x_k`, secant uses `x1` in its reporting) and shown as `"-"` if denominator zero.
- **Residuals**: Not used as stopping criterion in current drivers. Bisection records `f(x)` in history (useful for inspection) but stop is on successive midpoint error / exact checks. Jacobi/Gauss–Seidel do not compute `||Ax-b||` in the shown logic.
- **Convergence and divergence**: Convergence means the successive-error test is satisfied within `max_iterations` (or an exact/endpoint condition is met). Divergence/non-convergence appears as `converged=False` with messages like `"Maximum iterations reached."` or `"Numerical error: ..."`.
- **Tolerance (`tol`)**: Positive finite threshold for successive absolute error. Smaller `tol` => potentially more iterations, risk of hitting max iterations or floating-point limits.
- **Maximum iterations**: Positive integer cap; prevents infinite loops when not converging.
- **Initial guesses**: Newton needs one `x0`; Secant needs two `(x0,x1)`; Modified Secant needs `(x, delta)`; Bisection needs bracket `[a,b]`.
- **Bracketing intervals**: Bisection requires finite `a<b`, evaluable `f(a),f(b)`, finite values, and opposite signs unless an endpoint is already root.
- **Numerical stability**: Sensitive operations: division by `f'(x)`, by `f(x0)-f(x1)`, by diagonal `A[i,i]`, by denominators in modified secant; guarded by FP error handling in drivers/steps leading to `"Numerical error"`.
- **Singular matrices**: Not explicitly detected except indirect effects (e.g. zero diagonal rejected; singular nonzero-diagonal systems may behave badly) — no determinant/rank test shown.
- **Diagonal dominance**: Not checked; impacts Jacobi/Gauss–Seidel convergence likelihood but code does not enforce it.
- **Zero division and invalid mathematical domains**: Can arise in steps or in `f` evaluation (`make_function`/`func`). Domain errors from parsed expressions may appear as `FloatingPointError` during evaluation; bisection prep wraps eval issues as `ValueError`.

---

## E. Comparison Between Algorithms (only implemented methods)

### Root finding

| Method | Applicable problems | Required inputs | Convergence behavior (typical) | Accuracy / notes | Computational cost (per iter, rough) | Advantages | Disadvantages |
|---|---|---|---|---|---|---|---|
| Bisection | Continuous `f` with sign change on `[a,b]` | `a<b`, `f(a)f(b)<0` (or endpoint root) | Guaranteed under theory if bracket valid & continuous (ideal); linear rate | Steady reduction of bracket; stop by successive midpoint error in code | 1 function eval per iteration (plus initial evals in prep) | Robust bracketing method; no derivative | Needs bracket; slower; float equality checks for `f(c)==0` fragile |
| Newton–Raphson | Differentiable `f`, good `x0` | Initial guess `x0` | Often quadratic near simple root if conditions hold | Can be very accurate fast if convergent | 1 `f` eval + derivative eval (symbolic diff done in `newton_step` each call in code => overhead) | Fast convergence when close | Needs derivative (symbolic here), sensitive to `x0`, fails if `f'(x_k)≈0` or non-differentiable cases |
| Secant | `f` reasonably behaved, two guesses | `x0,x1` | Superlinear (~1.618) typically near root | No derivative needed | ~1 function eval per iteration (uses `f(x0),f(x1)` pattern in step) | No derivative; often faster than bisection | Needs two points; can diverge; risk if `f(x0)≈f(x1)` |
| Modified Secant | Similar to secant, chooses perturbation | `x, delta` | Depends on `delta` and smoothness | Approx derivative via perturbation | 2 function evals per iteration (`f(x)`, `f(x+delta*x)`) | Only one tracked point + `delta`; no symbolic derivative | `delta` choice critical; bad if `x==0` (perturbation 0); denominator can be small |

### Linear systems

| Method | Applicable problems | Required inputs | Convergence behavior (typical) | Accuracy / notes | Computational cost (per iter, rough) | Advantages | Disadvantages |
|---|---|---|---|---|---|---|---|
| Jacobi | Square `n×n` `A`, nonzero diagonal, iterative setting | `A,b,x0` (or default zeros), `tol,max_iter` | Not guaranteed; can converge for diagonally dominant / spectral-radius conditions (theory) | Stops on `||Δx||_∞<=tol` | O(n^2) per iteration (matrix-vector style operations in implementation) | Simple; component updates independent in form | Often slower; may diverge; no checks performed |
| Gauss–Seidel | Same as Jacobi | Same | Often faster than Jacobi when convergent; conditions similar in spirit | Stops on `||Δx||_∞<=tol` | O(n^2) per iteration, sequential updates | Usually faster than Jacobi; uses latest values | Sequential; still no convergence guarantee |

---

## F. Potential Discussion Questions (>=30), with answers

### Basic project understanding
1. **Q:** What are the two main categories of numerical methods implemented?  
   **A:** Root finding for `f(x)=0` (`RootSolver`) and iterative solvers for `A x=b` (`LinearSolver`).
2. **Q:** Which root-finding methods are implemented?  
   **A:** Bisection, Newton–Raphson, Secant, Modified Secant.
3. **Q:** Which linear iterative methods are implemented?  
   **A:** Jacobi and Gauss–Seidel.
4. **Q:** What class standardizes outputs across methods?  
   **A:** `SolverResult` (fields include method, value, converged, iterations, history, message).
5. **Q:** Where is expression parsing done and why separated?  
   **A:** `expression.py` (`parse_expression`) to safely/consistently parse user math strings into SymPy expressions with restrictions.
6. **Q:** Does the numerical layer require a GUI to run?  
   **A:** No. `solvers.py`, `expression.py`, and tests run without PySide6/GUI components.

### Mathematical foundations
7. **Q:** What is the Bisection midpoint formula?  
   **A:** `c=(a+b)/2`, with interval updates based on sign of `f(c)` vs `f(a)`.
8. **Q:** What is the Newton–Raphson update formula?  
   **A:** `x_{k+1}=x_k - f(x_k)/f'(x_k)`.
9. **Q:** How is `f'(x)` obtained in this Newton implementation?  
   **A:** Symbolic differentiation via SymPy (`sp.diff`) on the parsed expression, then lambdified.
10. **Q:** What is the Secant formula used (in effect)?  
    **A:** `x_{k+1}=x1 - f(x1)*(x0-x1)/(f(x0)-f(x1))` with updates `x0<-x1, x1<-x_new`.
11. **Q:** What is the Modified Secant formula?  
    **A:** `x_{k+1}=x_k - (delta*x_k*f(x_k)) / (f(x_k+delta*x_k)-f(x_k))`.
12. **Q:** Write the Jacobi update idea.  
    **A:** Update each `x_i` using previous iteration values of all other components, divided by `a_{ii}`.
13. **Q:** How does Gauss–Seidel differ from Jacobi?  
    **A:** It uses newly computed components immediately within the same iteration.
14. **Q:** What norm is used for linear successive error?  
    **A:** Infinity norm `||x_k-x_{k-1}||_∞`.
15. **Q:** What error is used for root successive stopping in the drivers?  
    **A:** Absolute difference of successive iterates `|x_k-x_{k-1}|` (with method-specific relative error reporting in history).

### Algorithm execution
16. **Q:** What happens if `f(a)` and `f(b)` have the same sign in Bisection?  
    **A:** `prepare_root` raises `ValueError("f(a) and f(b) must have opposite signs.")` (unless an endpoint is exactly a root).
17. **Q:** What if an endpoint is already a root in Bisection?  
    **A:** `prepare_root` returns it as `endpoint_root`; `RootSolver._solve` returns a converged result indicating root found at endpoint (no iterations run in that shortcut path).
18. **Q:** What is recorded in iteration 0 for linear solvers?  
    **A:** History row with iteration 0, current `Value`, and errors set to `"-"`.
19. **Q:** When does `run_iterations` stop?  
    **A:** When `||x-x_old||_∞ <= tol`, returning converged; if loop ends, returns not converged with `"Maximum iterations reached."`.
20. **Q:** How does Newton report derivative-symbolic failure?  
    **A:** `newton_step` raises `FloatingPointError` if derivative contains `Derivative` or lambdify fails; iteration driver converts to non-converged `"Numerical error: ..."`.
21. **Q:** What does Secant do after computing `x_new`?  
    **A:** Computes error vs `x1`, sets `x0=x1, x1=x_new`, stores history, checks tolerance.
22. **Q:** Why can Modified Secant be unstable if `x==0`?  
    **A:** Perturbation is `delta*x==0`, making the denominator/step formula problematic.

### Python implementation
23. **Q:** How does `make_function` handle symbolic vs numeric inputs?  
    **A:** If input is `sp.Basic`, returns `expr.subs(var,v)`; otherwise lambdifies and evaluates numerically with checks for complex/finite results.
24. **Q:** What does `prepare_linear` reject?  
    **A:** Non-square/non-2D A, bad shapes, non-finite values, any zero diagonal, invalid/non-finite `x0`.
25. **Q:** Why does code use `np.errstate(..., 'raise')` in drivers?  
    **A:** To turn floating-point issues into caught exceptions and return controlled `SolverResult` error messages.
26. **Q:** What is `extract_root`’s priority for finding the root value?  
    **A:** Looks in last history row for keys `"Midpoint (x)"`, then `"x1"`, then `"x"`; falls back to `result.value`.
27. **Q:** How are complex numeric evaluations handled in `make_function`?  
    **A:** If imag magnitude > 1e-12 raise `FloatingPointError`; if small, use real part.
28. **Q:** What does `SolverResult.values` do?  
    **A:** Normalizes `value` into a list (handles NumPy arrays, sequences except str/bytes, scalars).

### Error and convergence analysis
29. **Q:** What is the stopping test for linear methods?  
    **A:** `||x^{(k)}-x^{(k-1)}||_∞ <= tol`.
30. **Q:** Why might relative error be shown as `"-"`?  
    **A:** When the denominator is zero (e.g. `||x||_∞==0` for linear, or `x_k==0` in some root relative computations).
31. **Q:** Does the code use `|f(x)|` as a stopping criterion?  
    **A:** No. Stopping is based on successive iterate differences (and special exact/endpoint checks in some root cases). Bisection may record `f(x)` but does not stop on its magnitude in the implemented loop logic shown.
32. **Q:** What message indicates convergence in iteration drivers?  
    **A:** `"Convergence achieved."` (with some method-specific variants like `"Root found at interval endpoint."`, `"Exact root found."`).

### Edge cases and limitations
33. **Q:** What happens if `max_iterations` is not a positive integer?  
    **A:** `LinearSolver`/`RootSolver` raise `ValueError` (`bool` rejected, must be int >= 1).
34. **Q:** Can Jacobi/Gauss–Seidel handle a zero diagonal?  
    **A:** No. `prepare_linear` raises `ValueError("Diagonal elements cannot be zero.")`.
35. **Q:** What if Newton encounters a non-differentiable symbolic result?  
    **A:** `newton_step` raises `FloatingPointError` if the differentiated expression still contains `Derivative`.
36. **Q:** Why is `f(c)==0` in Bisection potentially unreliable?  
    **A:** It’s an exact float equality check; rounding may prevent it even when very close.

### Algorithm comparisons
37. **Q:** Why choose Bisection over Newton–Raphson?  
    **A:** If you have a valid bracket and want robustness without derivatives (and can accept slower convergence).
38. **Q:** Why choose Newton–Raphson over Secant?  
    **A:** If derivative is available/reliable and you have a good initial guess (potentially faster quadratic convergence), accepting derivative cost/sensitivity.
39. **Q:** Why might Gauss–Seidel converge faster than Jacobi?  
    **A:** It uses updated components within the same iteration, often improving convergence speed when convergent (no guarantee).
40. **Q:** Why is a stopping tolerance necessary?  
    **A:** To define when an approximation is “good enough” and to avoid infinite iteration; real arithmetic and iterative methods need a practical stopping rule.
41. **Q:** What is the difference between residual and approximation error here?  
    **A:** Approximation (successive) error is `||x_k-x_{k-1}||` (or `|Δx|`) used for stopping; residual (e.g. `||Ax_k-b||` or `|f(x_k)|`) is not used as the stopping criterion in the implemented drivers (though some values like `f(x)` may be recorded in Bisection history).

(You can add more by expanding edge cases per method, but the list above meets “at least 30 questions with answers”.)

---

## Important Files Checklist (study before discussion)

Ranked by importance (numerical focus, GUI excluded):

### 1) Essential (mathematical algorithms and implementations)
1. **`solvers.py`** (top priority)
   - Contains: `SolverResult`, validation (`prepare_linear`, `prepare_root`), drivers (`run_iterations`, `run_root_iterations`), step functions, `LinearSolver`, `RootSolver`, `make_function`, `extract_root`, demo `__main__`.
   - Focus functions: `prepare_root`, `bisection_step`, `newton_step`, `secant_step`, `modified_secant_step`, `run_root_iterations`, `jacobi_step`, `gauss_seidel_step`, `run_iterations`, `LinearSolver.*`, `RootSolver.*`.
   - Why: core algorithms, stopping rules, error handling, and result structures live here.
   - Concepts demonstrated: bracketing, Newton/secant/modified secant formulas, Jacobi/Gauss–Seidel iterations, infinity-norm stopping, FP error handling, history logging.

2. **`expression.py`**
   - Contains: `ExpressionError`, whitelists/transformations, token validation, `parse_expression`, helper functions for log forms.
   - Focus functions: `parse_expression`, `_validate_tokens`, `_check_constant_is_real`.
   - Why: defines how `f(x)` strings become safe symbolic functions used by Newton and numeric evaluation.
   - Concepts demonstrated: safe parsing, restricted namespaces, implicit multiplication and `^` handling, domain/realness checks for constants, variable restrictions.

### 2) Important (shared utilities, validation, result structures)
3. **`tests/test_expression.py`**
   - Contains: tests for parsing rules, function behaviors, validation errors, and solver integration cases (including domain/failure expectations).
   - Focus areas: `ParseBasics`, `Functions`, `ValidationErrors`, `SolverIntegration`.
   - Why: shows intended behavior and edge cases (what should raise, what should converge). Useful to recall expected outcomes.
   - Concepts demonstrated: expected roots for sample expressions, error reporting behavior (`FloatingPointError`/`ValueError`/`ExpressionError`), domain failure cases.

### 3) Supporting (tests/examples context)
4. **`README.md`** (numerical parts)
   - Contains: project overview, method list, setup/run notes (includes running solver demo). Focus on “How to run the numerical solver independently…” and method descriptions.
   - Why: quick high-level summary and runnable commands.
   - Concepts demonstrated: high-level mapping of methods to usage.

5. **`requirements.txt`**
   - Contains: runtime dependency list (`PySide6`, `numpy`, `sympy`).
   - Why: know what runtime deps are required; pandas/tabulate are optional lazy imports for export helpers only.
   - Concepts demonstrated: environment expectations.

### Explicitly excluded (do not study for this discussion focus)
- `main.py`, `gui/*` (all GUI files): not needed to explain numerical methods/algorithms/code logic above.
- `__pycache__/*`, `.venv/*`: generated/environment files.
