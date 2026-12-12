"""The look of every chart in docs/figures/: the palette, the fonts, the bars and saving.

The design follows the Visual Analytics course (after Few and Tufte): bars from zero with no
border, one bar per part and no stacks, points only where the scale cannot start at zero, a
legend with no border or labels on the bars, thin grid lines. Every chart has the same three
colours: red for what has to stand out, grey for what it is compared with, pale grey for the
rest. Import pyplot from here (plot_style.plt), so the Agg backend is set before it loads and the
charts can be drawn without a screen.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

from paths import FIGURES  # noqa: E402

OUT = FIGURES
RED, GREY, PALE = "#a8261c", "#7f8589", "#b5babd"
INK, INK_2, GRID, SURFACE = "#0b0b0b", "#52514e", "#dddcd8", "#ffffff"

plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 11,
    "text.color": INK, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK_2,
    "axes.edgecolor": INK_2, "axes.linewidth": 0.8, "axes.facecolor": SURFACE, "figure.facecolor": SURFACE,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False,
})


def figure(title, height, ncols=1, **shared):
    """A figure 8 inches wide with its title at the top left; the layout places the rest."""
    fig, axes = plt.subplots(1, ncols, figsize=(8, height), dpi=200, layout="constrained", **shared)
    fig.suptitle(title, x=0.012, ha="left", fontsize=13, fontweight="bold")
    return fig, axes


def legend(fig, entries, handles=None):
    """A legend with no border to the right of the bars, at the top. entries: (label, colour)."""
    fig.legend(handles or [Patch(color=colour) for _, colour in entries], [label for label, _ in entries],
               loc="outside right upper", fontsize=10, handlelength=0.9, handleheight=0.9, handletextpad=0.5,
               labelspacing=0.5)


def save(fig, name):
    """Write a chart to docs/figures/<name>."""
    fig.savefig(OUT / name)
    plt.close(fig)
    print(f"docs/figures/{name}")


def rows(ax, names, series, label=None, intervals=None, xlabel=None):
    """Horizontal bars from zero, one group per name and one touching bar per series, the first
    name at the top. series: (label, colour, values). With label, each bar carries its value and
    the scale is left out; with intervals, each bar has its 95% interval and the scale stays."""
    height = 0.72 / len(series)
    for i, (_, colour, values) in enumerate(series):
        for g, value in enumerate(values):
            y = -g + (len(series) - 1) / 2 * height - i * height
            ax.barh(y, value, height=height, color=colour, linewidth=0, zorder=2)
            if label:
                ax.annotate(label(value).replace("-", "−"), (value, y), xytext=(4 if value >= 0 else -4, 0),
                            textcoords="offset points", ha="left" if value >= 0 else "right", va="center",
                            fontsize=9.5, color=INK)
            if intervals:
                ax.plot(intervals[i][g], [y, y], color=INK, linewidth=1, zorder=3)
    ax.set_yticks([-g for g in range(len(names))], names, color=INK)
    ax.set_ylim(-len(names) + 0.4, 0.6)
    ax.tick_params(axis="y", length=0)
    ax.axvline(0, color=INK_2, linewidth=0.8, zorder=3)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    if label:
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)
    else:
        ax.set_xlabel(xlabel)


def column(ax, x, value, colour, width):
    """One vertical bar from zero with its 95% interval as a thin line. value: (point, low, high)."""
    point, low, high = value
    ax.bar(x, point, width=width, color=colour, linewidth=0, zorder=2)
    ax.plot([x, x], [low, high], color=INK, linewidth=1, zorder=3)


def columns(ax, names, series, width=0.3):
    """Vertical bars from zero, one group per name and one touching bar per series, each with its
    95% interval as a thin line. series: (label, colour, values), a value is (point, low, high)."""
    for i, (_, colour, values) in enumerate(series):
        for g, value in enumerate(values):
            column(ax, g + (i - (len(series) - 1) / 2) * width, value, colour, width)
    ax.set_xticks(range(len(names)), names, color=INK)
    ax.set_xlim(-0.6, len(names) - 0.4)
    ax.tick_params(axis="x", length=0)
    ax.grid(axis="x", visible=False)
