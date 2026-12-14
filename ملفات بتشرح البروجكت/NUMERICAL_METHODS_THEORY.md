# Numerical Methods Theory (Academic Study Guide)

> Scope note: This guide is organized around **topics that appear in the implemented project** (`solvers.py`, `expression.py`, tests) plus clearly labeled **supplementary standard Numerical Methods topics** that are common in a university curriculum but **not implemented** in this codebase (marked as *Supplementary / not implemented in this project*). Do **not** claim unimplemented methods exist in the app.

---

## 1) Numerical errors (classifications)

### Definition
Numerical error is the difference between the exact mathematical value and the value obtained by a numerical method/computation due to approximation, representation limits, or algorithmic truncation/rounding.

### Classifications (common)
- **Inherent/input error**: uncertainty in measured/input data.
- **Round-off error**: from finite-precision arithmetic (floating point).
- **Truncation/discretization error**: from approximating infinite/continuous processes by finite steps (e.g. series truncation, step methods) — context-dependent.
- **Propagation error**: growth of earlier errors through subsequent operations/iterations.

### Relevance to this project
- Iterative solvers stop by **successive-step** criteria (`|Δx|` or `||Δx||_∞`), not directly by true error to an unknown exact root/solution.
- Floating-point failures are caught and surfaced as messages like `"Numerical error: ..."` in `SolverResult`.

---

## 2) Absolute error, relative error, percentage error

### Definitions
Let \( x_{true} \) be the true value and \( x_{approx} \) an approximation.

- **Absolute error**: \( E_a = |x_{true} - x_{approx}| \) (when true known).
- **Relative error**: \( E_r = \frac{|x_{true} - x_{approx}|}{|x_{true}|} \), defined carefully when \( x_{true}\neq 0 \).
- **Percentage (relative %) error**: \( E_{rp} = E_r \times 100\% \).

### How this project reports errors (implemented)
- **Linear (`run_iterations`)**:  
  - Absolute: \( \|\Delta x^{(k)}\|_\infty = \|x^{(k)}-x^{(k-1)}\|_\infty \)  
  - Relative (%): \( 100\cdot \frac{\|\Delta x^{(k)}\|_\infty}{\|x^{(k)}\|_\infty} \) if \( \|x^{(k)}\|_\infty != 0 \) else `"-"` (stored as string in history in that case).
- **Root methods (`run_root_iterations`)**:  
  - Bisection/Newton/Modified Secant: absolute \( |\Delta x^{(k)}| = |x^{(k)}-x^{(k-1)}| \). Relative (%) computed as \( \texttt{round}(|\Delta x^{(k)}|/|x^{(k)}|*100,2) \) when \( x^{(k)}!=0 \) else `"-"`.  
  - Secant: absolute \( |x_{new}-x_1| \); relative (%) based on \( x_1 \) in that step’s reporting when \( x_1!=0 \) else `"-"`.
- **Important**: These are **successive (step) errors**, not guaranteed bounds on true error to the exact solution unless additional theory applies.

---

## 3) Significant digits and precision

### Concepts
- **Significant digits**: digits that carry meaning about precision.
- **Precision**: detail level of representation; in computing tied to floating-point format (e.g. binary64). In this project, Python floats (NumPy/Python `float`) are used; formatting in helpers may use g-formatting (e.g. `%.10g`) for display.

### Project notes
- No explicit significant-digit tracking algorithm is implemented; results are floating-point values and formatted for display in UI/export helpers.

---

## 4) Root finding — overview (project)

Implemented in `RootSolver`: **Bisection**, **Newton–Raphson**, **Secant**, **Modified Secant**. All operate on a callable `f(x)` (from `make_function` after `expression.parse_expression`).

Common driver behavior (`run_root_iterations`): records iteration 0, runs up to `max_iterations`, catches `ArithmeticError/FloatingPointError` as `"Numerical error: ..."`, stops on successive absolute error `|Δx| <= tol` (method-dependent exact history fields).

---

## 5) Bisection method

### Definition/purpose
Find a root of continuous \( f(x)=0 \) on \([a,b]\) when \( f(a)f(b)<0 \) (sign change). Bracketing method.

### Governing steps
- \( c_k = \frac{a_k+b_k}{2} \)
- If \( f(c_k)=0 \): root found.
- If \( \operatorname{sign}(f(a_k))\neq \operatorname{sign}(f(c_k)) \): \( b_{k+1}=c_k, a_{k+1}=a_k \)
- Else: \( a_{k+1}=c_k, b_{k+1}=b_k \)

### Conditions/assumptions
- \( f \) continuous on \([a,b]\) (mathematical assumption); implementation requires evaluable finite \( f(a),f(b) \) and opposite signs unless endpoint is exactly a root.

### Stopping (project)
- Successive midpoint absolute error \( |x_k-x_{k-1}|\le tol \) (using recorded midpoint sequence), or exact endpoint/root checks (`f==0` in checks), or max iterations.

### Pros/cons
- Pros: robust if bracket valid; no derivative.
- Cons: slow linear-like behavior in practice for tight tol relative to bisection steps; needs bracket; code uses exact float comparisons against 0 in places (fragile).

### Failure cases (project)
- Invalid bracket/same sign/non-finite evals -> `ValueError` from `prepare_root`/validation.
- Runtime non-finite/arith errors -> non-converged `"Numerical error: ..."`.

---

## 6) False Position (Regula Falsi) (*Supplementary / not implemented*)

### Definition
Bracketing method using a linear interpolation (secant line between endpoints) to choose the next point instead of the midpoint.

### Typical formula
\( c = \frac{a f(b)-b f(a)}{f(b)-f(a)} \) (when \( f(b)\neq f(a) \)), then update bracket by sign test like bisection.

### Notes
Not present in `RootSolver`/`solvers.py`. Mention only as course theory if asked; do not claim implementation.

---

## 7) Fixed Point Iteration (*Supplementary / not implemented*)

### Idea
Rewrite \( f(x)=0 \) as \( x=g(x) \), iterate \( x_{k+1}=g(x_k) \). Convergence depends on \( |g'(x^*)|<1 \) near fixed point \( x^* \) (typical condition).

Not implemented in this project.

---

## 8) Newton–Raphson method

### Definition/purpose
Open method using tangent approximation: \( x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)} \).

### Derivation (brief)
Linearize \( f \) at \( x_k \): \( f(x_k+h)\approx f(x_k)+h f'(x_k)=0 \Rightarrow h=-f/f' \).

### Conditions
- \( f \) differentiable; \( f'(x_k)\neq 0 \); good initial guess improves chances.

### Project implementation notes
- `f'` computed symbolically by SymPy `sp.diff` in `newton_step` each call (no caching). If derivative still contains `Derivative` or lambdify fails -> `FloatingPointError` converted to `"Numerical error"`. Uses `make_function` for numeric `f`.

### Pros/cons
- Fast (quadratic) near simple root under good conditions; needs derivative and good start; can diverge or hit zero derivative.

---

## 9) Secant method

### Formula
\( x_{k+1}=x_k - f(x_k)\frac{x_{k-1}-x_k}{f(x_{k-1})-f(x_k)} \) (algebraically equivalent forms). Project uses: `x1 - f(x1)*((x0-x1)/(f(x0)-f(x1)))` with pair updates.

### Notes
No derivative required; needs two initial guesses. Superlinear convergence typically near root when well-behaved. Fails if \( f(x_0)\approx f(x_1) \).

---

## 10) Modified Secant method

### Formula
\( x_{k+1}=x_k - \frac{\delta x_k f(x_k)}{f(x_k+\delta x_k)-f(x_k)} \).

### Notes
Approximates derivative via relative perturbation. `delta` is user/input parameter (stored with state in some returns). If \( x_k==0 \), perturbation term \( \delta x_k==0 \) is problematic. Requires two values `[x, delta]` in this API.

---

## 11) Interpolation (*Supplementary / not implemented in core solvers*)

### Lagrange Interpolation
Given points \((x_i,y_i)\),  
\( L(x)=\sum_{i=0}^{n} y_i \ell_i(x),\quad \ell_i(x)=\prod_{j\neq i}\frac{x-x_j}{x_i-x_j}\).

### Newton Divided Differences
Construct polynomial incrementally using divided differences \( f[x_0,\ldots,x_k] \). Useful for adding points (theory). Not implemented in `solvers.py`.

---

## 12) Linear systems — overview (project)

`LinearSolver` solves \( A x=b \) iteratively: **Jacobi**, **Gauss–Seidel**. Validation via `prepare_linear`: square `A`, matching `b`, finite values, **no zero diagonal**, valid `x0` (default zeros). Stopping: \( \|x^{(k)}-x^{(k-1)}\|_\infty \le tol \) or max iterations. No convergence-precheck (no spectral radius / diagonal dominance enforcement).

---

## 13) Gaussian Elimination, Gauss–Jordan, LU Decomposition (*Supplementary / not directly implemented as named methods*)

- **Gaussian Elimination**: forward elimination to upper triangular then back substitution. (*Not implemented as a solver class in this project.*)
- **Gauss–Jordan**: reduce to reduced row echelon form. (*Not implemented.*)
- **LU Decomposition**: factor \( A=LU \) (forms vary), solve \( Ly=b, Ux=y \). (*Not implemented.*)

The project implements **iterative** Jacobi/Gauss–Seidel only.

---

## 14) Jacobi Iteration

### Formula
\( x_i^{(k+1)}=\frac{b_i-\sum_{j\neq i}a_{ij}x_j^{(k)}}{a_{ii}} \), \( a_{ii}\neq 0 \).

### Project form
`x^{(k+1)} = (b - (A@x - diag(A)*x)) / diag(A)` (vectorized form equivalent to component formula).

---

## 15) Gauss–Seidel Iteration

### Formula
\( x_i^{(k+1)}=\frac{b_i-\sum_{j<i}a_{ij}x_j^{(k+1)}-\sum_{j>i}a_{ij}x_j^{(k)}}{a_{ii}} \).

### Project behavior
Updates `x_new[i]` in place inside a row loop (uses latest values immediately).

---

## 16) Matrix properties, diagonal dominance, convergence/divergence

### Diagonal dominance (definition, common)
Row diagonal dominant if \( |a_{ii}|\ge \sum_{j\neq i}|a_{ij}| \) for all \(i\) (strict if all strict). Can imply convergence for Jacobi/Gauss–Seidel under certain conditions (theory) — **not checked in code**.

### Convergence/divergence (project reality)
- No guarantee checked. Success means successive infinity-norm difference <= `tol` within `max_iterations`. Divergence/nonconvergence -> `converged=False` with messages like max iterations reached or numerical error.

---

## 17) Expression parsing conventions (project-specific math rules)

From `expression.py` docstring/comments and behavior:
- Variable: only `x` (by default).
- `^` converted to exponentiation via parsing transformation.
- Implicit multiplication supported (e.g. `2x`, `2(x+1)`, `(x+1)(x-1)`).
- Functions (whitelisted): `ln`, `log` (base 10 by default in wrapper), `log10`, `log2`, `sin`,`cos`,`tan`,`asin`,`acos`,`atan`,`sqrt`,`exp`,`abs`,`sinh`,`cosh`,`tanh`.
- Constants: `pi`, `e`, `E`.
- **Angles in radians** (stated in project docs/tests context).
- `ln` = natural log; `log` = base 10 (calculator convention) per docstring; `log10` base 10, `log2` base 2.
- Names case-sensitive. No strings, no unknown names/operators.

---

## 18) What is NOT implemented (do not claim)
- False Position, Fixed Point Iteration (as solvers).
- Interpolation methods (Lagrange/Newton divided differences) as solver features.
- Direct linear solvers: Gaussian elimination, Gauss–Jordan, LU decomposition (as named methods in `solvers.py`).
- Residual-based stopping (`||Ax-b||`, `|f(x)|` threshold) as primary criterion in current drivers (Bisection records `f(x)` in history but stop is successive error/endpoint/exact checks in code paths described).

If examiners ask about these, state they are standard course topics but **not implemented in this codebase** unless you point to other files (none found).