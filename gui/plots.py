"""Matplotlib canvases embedded in Qt.

Every plot widget is a plain QWidget containing a matplotlib toolbar plus a
FigureCanvas, so pages only call high-level plot methods.
"""

import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from PySide6.QtWidgets import QWidget, QVBoxLayout

# Distinct, colorblind-friendly markers for up to 4 compared methods.
MARKER_COLORS = ["#dc2626", "#16a34a", "#d97706", "#7c3aed"]


class PlotWidget(QWidget):
    """A reusable matplotlib canvas with navigation toolbar."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(constrained_layout=True)
        self.figure.set_facecolor("white")
        self.canvas = FigureCanvas(self.figure)
        self.toolbar = NavigationToolbar(self.canvas, self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        layout.addWidget(self.toolbar)
        layout.addWidget(self.canvas, 1)

    # ------------------------------------------------------------- helpers
    def _fresh_axes(self, xlabel, ylabel, title):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        return ax

    @staticmethod
    def _error_series(result):
        """Return (iterations, absolute_errors) skipping non-numeric rows."""
        iterations, errors = [], []
        for row in result.history:
            err = row.get("Absolute Error", "-")
            if isinstance(err, str):
                continue
            if not np.isfinite(float(err)):
                continue
            iterations.append(int(row["Iteration"]))
            errors.append(float(err))
        return iterations, errors

    # ------------------------------------------------------------ root page
    def plot_function(self, func, x_min, x_max, results, root_getter):
        ax = self._fresh_axes("x", "f(x)", "Function plot with approximate roots")
        xs = np.linspace(x_min, x_max, 800)
        with np.errstate(all="ignore"):
            ys = np.asarray(func(xs), dtype=float)
        mask = np.isfinite(ys)
        ax.plot(xs[mask], ys[mask], color="#2563eb", lw=1.8, label="f(x)")
        ax.axhline(0.0, color="#9ca3af", lw=0.8, ls="--")
        for i, result in enumerate(results):
            try:
                root = root_getter(result)
            except Exception:
                continue
            color = MARKER_COLORS[i % len(MARKER_COLORS)]
            ax.scatter([root], [0.0], s=55, color=color, zorder=5,
                       label=f"{result.method} (root ≈ {root:.6g})")
        ax.legend(fontsize=8, loc="best")
        self.canvas.draw_idle()

    def plot_root_convergence(self, results):
        ax = self._fresh_axes("Iteration", "Absolute error",
                              "Convergence of root-finding methods")
        plotted = False
        for i, result in enumerate(results):
            iterations, errors = self._error_series(result)
            if not errors:
                continue
            plotted = True
            color = MARKER_COLORS[i % len(MARKER_COLORS)]
            ax.semilogy(iterations, errors, "o-", color=color, ms=3, lw=1.2,
                        label=result.method)
        if not plotted:
            ax.text(0.5, 0.5, "No convergence data available",
                    ha="center", va="center", transform=ax.transAxes,
                    color="#6b7280")
        else:
            ax.legend(fontsize=8, loc="best")
        self.canvas.draw_idle()

    # ---------------------------------------------------------- linear page
    def plot_linear_convergence(self, results):
        ax = self._fresh_axes("Iteration",
                              "Error norm ||x(k+1) - x(k)|| (inf)",
                              "Convergence of iterative linear solvers")
        plotted = False
        for i, result in enumerate(results):
            iterations, errors = self._error_series(result)
            if not errors:
                continue
            plotted = True
            color = MARKER_COLORS[i % len(MARKER_COLORS)]
            ax.semilogy(iterations, errors, "o-", color=color, ms=3, lw=1.2,
                        label=result.method)
        if not plotted:
            ax.text(0.5, 0.5, "No convergence data available",
                    ha="center", va="center", transform=ax.transAxes,
                    color="#6b7280")
        else:
            ax.legend(fontsize=8, loc="best")
        self.canvas.draw_idle()
