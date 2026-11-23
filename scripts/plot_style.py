"""The look of every chart in docs/figures/: colors, fonts, the title block and saving.

The colors are checked for color blindness. Import pyplot from here (plot_style.plt), so the Agg
backend is set before it loads and the charts can be drawn without a screen.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from paths import FIGURES  # noqa: E402

OUT = FIGURES
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK_2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"

plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 11,
    "text.color": INK, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK,
    "axes.edgecolor": GRID, "axes.facecolor": SURFACE, "figure.facecolor": SURFACE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "x", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False,
})


def figure(title, subtitle, height):
    """A chart of one panel, with its title and subtitle at the top left."""
    fig, ax = plt.subplots(figsize=(8, height), dpi=200)
    fig.text(0.02, 0.97, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.42 / height, subtitle, fontsize=10.5, color=INK_2, va="top")
    ax.tick_params(axis="y", length=0)
    return fig, ax


def save(fig, name, top, left=0.2):
    """Fit a one-panel chart under its title block and write it to docs/figures/<name>."""
    fig.subplots_adjust(left=left, right=0.95, top=top, bottom=0.14)
    fig.savefig(OUT / name)
    plt.close(fig)
    print(f"docs/figures/{name}")


def panels(title, subtitle, height, n, title_size=14):
    """A chart of n panels side by side that share both axes, with its title block."""
    fig, axes = plt.subplots(1, n, figsize=(8, height), dpi=200, sharey=True, sharex=True)
    fig.text(0.02, 0.97, title, fontsize=title_size, fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.42 / height, subtitle, fontsize=10.5, color=INK_2, va="top")
    return fig, axes


def save_panels(fig, name, top, bottom):
    """Fit a chart of panels under its title block and write it to docs/figures/<name>."""
    fig.subplots_adjust(left=0.1, right=0.985, top=top, bottom=bottom, wspace=0.07)
    fig.savefig(OUT / name)
    plt.close(fig)
    print(f"docs/figures/{name}")
