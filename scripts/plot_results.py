"""Charts of the pilot and of the full runs for the README, from saved results. Sends no request.

One chart per question, in docs/figures/. For the pilot of 7 and 8 November, with judges v1 and v2
and the setup C0 of that time: the judges' kappa (judge_kappa.png), their claims
(judge_claims.png), why judge and tests disagree (disagreements.png), the methods passing
before and after the feedback (setups_first_final.png), and the judge's TPR and TNR with their
intervals (judge_rates.png, from pilot_controls.py). For the full runs on the 61 test classes,
with 4000 and with 8000 tokens for the coder: the methods passing before and after the feedback
in every run (full_runs_compared.png), the gain of each setup with its 95% interval
(full_differences.png), what a rewrite does after a NOT OK (full_after_rejection.png), the
judge against the tests (full_judge.png) and, from our labels, who is right when the two disagree
(labels_who_is_right.png).

The design follows the Visual Analytics course (after Few and Tufte): bars from zero with no
border, one bar per part and no stacks, points only where the scale cannot start at zero, a
legend with no border or labels on the bars, thin grid lines. Every chart has the same three
colours: red for what has to stand out, grey for what it is compared with, pale grey for the
rest. In the charts of the full runs red is 4000 tokens and grey is 8000.

    .venv/bin/python scripts/plot_results.py
"""
import csv
import json
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import analyze  # noqa: E402
import harness  # noqa: E402
import judge  # noqa: E402
import pilot_controls  # noqa: E402
import pilot_report  # noqa: E402

ROOT = harness.ROOT
OUT = ROOT / "docs/figures"
# One palette for every chart: red for what has to stand out, grey for what it is compared with,
# pale grey for the rest. In the full runs red is 4000 tokens, grey 8000 and pale grey the pilot.
RED, GREY, PALE = "#a8261c", "#7f8589", "#b5babd"
INK, INK_2, GRID, SURFACE = "#0b0b0b", "#52514e", "#dddcd8", "#ffffff"
JUDGES = [("v1", "low"), ("v1", "medium"), ("v2", "low"), ("v2", "medium")]
# The full runs under the two limits of output tokens for the coder. The control is C2 where the
# coder gets the verdict without the judge's reason.
COMPARED = [("4000 tokens, three repetitions", {"C2": [f"C2-9b-4k-r{i}" for i in (1, 2, 3)],
                                                "C3": [f"C3-9b-4k-r{i}" for i in (1, 2, 3)],
                                                "Control": [f"C2n-9b-4k-r{i}" for i in (1, 2, 3)]}),
            ("8000 tokens, three repetitions", {"C2": [f"C2-9b-8k-r{i}" for i in (1, 2, 3)],
                                                "C3": [f"C3-9b-8k-r{i}" for i in (1, 2, 3)],
                                                "Control": [f"C2n-9b-8k-r{i}" for i in (1, 2, 3)]})]
LIMITS = [("4000 tokens", RED, COMPARED[0][1]), ("8000 tokens", GREY, COMPARED[1][1])]
# The first run with 4000 tokens, of 12 November, with its control of 19 November. It came before
# the repetitions and has its own row; the totals of the repetitions leave it out.
EARLIER = {COMPARED[0][0]: {"C2": "C2-9b", "C3": "C3-9b", "Control": "C2n-9b"}}
# The sheets of label_sheet.py that have our consensus labels.
LABELLED = [("Pilot, 10 development classes", "pilot_9b"), ("C2 with 4000 tokens, repetition 1", "C2-9b-4k-r1")]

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
                ax.annotate(label(value).replace("-", "\u2212"), (value, y), xytext=(4 if value >= 0 else -4, 0),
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


def judge_kappa(task_ids):
    with pilot_report.ADJUDICATION.open(encoding="utf-8") as f:
        decided = {(r["task_id"], r["method_name"]): r["who_is_right"] for r in csv.DictReader(f)}
    names, k_tests, k_labels = [], [], []
    for version, effort in JUDGES:
        results = pilot_report.load(judge.folder("C0", version, effort), task_ids)
        judged = [dict(m, task_id=t) for t, r in results.items() for m in r["methods"] if not m.get("auto")]
        corrected = []
        for m in judged:
            who = decided.get((m["task_id"], m["method_name"]), "tests")
            if who != "unclear":
                corrected.append(dict(m, passed=bool(m["passed"]) != (who == "judge")))
        names.append(f"{version}, {effort}")
        k_tests.append(judge.agreement(judged)["kappa"])
        k_labels.append(judge.agreement(corrected)["kappa"])

    fig, ax = figure("Against our corrected labels the judges agree much more", 3.4)
    series = [("against the tests", GREY, k_tests), ("against our corrected labels", RED, k_labels)]
    rows(ax, names, series, label=lambda v: f"{v:.2f}")
    ax.set_xlim(min(0, *k_tests, *k_labels) - 0.08, 1)
    ax.set_title("Cohen's kappa of each judge on the 38 methods of the pilot\n(0 is chance, 1 is full agreement)",
                 fontsize=10, color=INK_2, loc="left")
    legend(fig, [(label, colour) for label, colour, _ in series])
    save(fig, "judge_kappa.png")


def judge_claims():
    with (ROOT / "runs/pilot_claims.csv").open(encoding="utf-8") as f:
        claims = list(csv.DictReader(f))
    names, true, false = [], [], []
    for version, effort in JUDGES:
        mine = [c for c in claims if f"{version}-{effort}" in c["judges"].split()]
        names.append(f"{version}, {effort}")
        true.append(sum(c["true"] == "True" for c in mine))
        false.append(len(mine) - true[-1])

    fig, ax = figure("With medium effort every claim we ran was true", 3.4)
    series = [("true claims", GREY, true), ("false claims", RED, false)]
    rows(ax, names, series, label=str)
    ax.set_xlim(0, max(true + false) * 1.1)
    ax.set_title("Concrete claims in the NOT OK reasons of each judge, checked by running the code",
                 fontsize=10, color=INK_2, loc="left")
    legend(fig, [(label, colour) for label, colour, _ in series])
    save(fig, "judge_claims.png")


def disagreements():
    with pilot_report.ADJUDICATION.open(encoding="utf-8") as f:
        cases = list(csv.DictReader(f))
    names = {"hidden requirement": "the tests ask for something\nthe docstring does not say",
             "wrong docstring example": "the docstring example\nis wrong",
             "bug the tests miss": "a real bug that\nno test checks",
             "coder bug": "a coder bug that\nthe tests catch",
             "edge case outside the docstring": "an edge case outside\nthe docstring"}
    sides = {"judge": ("the judge is right", RED), "tests": ("the tests are right", GREY),
             "unclear": ("unclear", PALE)}
    counts = Counter((r["category"], r["who_is_right"]) for r in cases)
    order = sorted(counts, key=lambda k: -counts[k])

    fig, ax = figure("Most disagreements are not the judge's fault", 3.9)
    for y, (category, who) in enumerate(order):
        ax.barh(-y, counts[(category, who)], height=0.6, color=sides[who][1], linewidth=0, zorder=2)
        ax.annotate(str(counts[(category, who)]), (counts[(category, who)], -y), xytext=(4, 0),
                    textcoords="offset points", va="center", fontsize=9.5, color=INK)
    ax.set_yticks([-y for y in range(len(order))], [names[c] for c, _ in order], fontsize=10, color=INK)
    ax.set_ylim(-len(order) + 0.4, 0.6)
    ax.tick_params(axis="y", length=0)
    ax.axvline(0, color=INK_2, linewidth=0.8, zorder=3)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])
    ax.grid(visible=False)
    ax.set_xlim(0, max(counts.values()) * 1.1)
    ax.set_title(f"The {len(cases)} pilot methods on which a judge and the tests disagree, read by hand",
                 fontsize=10, color=INK_2, loc="left")
    legend(fig, [sides[w] for w in ("judge", "tests", "unclear") if any(who == w for _, who in order)])
    save(fig, "disagreements.png")


def setups_first_final(task_ids):
    runs = [("C0, run 1 (no feedback)", "C0"), ("C0, run 2 (no feedback)", "C0-r2"), ("C2", "C2-v2-medium")]
    names, first, final = [], [], []
    for label, name in runs:
        results = pilot_report.load(ROOT / "runs" / name, task_ids)
        methods = [m for r in results.values() for m in r["methods"]]
        names.append(label)
        first.append(sum(m.get("passed_first", m["passed"]) for m in methods))
        final.append(sum(m["passed"] for m in methods))

    fig, ax = figure("The first versions vary more than the feedback changes them", 3.0)
    series = [("first versions", GREY, first), ("final versions", RED, final)]
    rows(ax, names, series, label=str)
    ax.set_xlim(0, 38 * 1.08)
    ax.set_title("Methods passing their tests, of 38, on the 10 development classes", fontsize=10, color=INK_2,
                 loc="left")
    legend(fig, [(label, colour) for label, colour, _ in series])
    save(fig, "setups_first_final.png")


def judge_rates():
    path = ROOT / "runs/pilot_controls.json"
    if not path.exists():
        print("runs/pilot_controls.json is missing: run scripts/pilot_controls.py first")
        return
    rates = json.loads(path.read_text(encoding="utf-8"))["judge_v2_medium"]
    names = [f"{label}\n{r['n_passing']} passing, {r['n_failing']} failing" for label, r in rates.items()]
    series = [("TPR: passing methods\ncalled OK", GREY, [r["tpr"] for r in rates.values()]),
              ("TNR: failing methods\ncalled NOT OK", RED, [r["tnr"] for r in rates.values()])]
    intervals = [[r["tpr_ci"] for r in rates.values()], [r["tnr_ci"] for r in rates.values()]]

    fig, ax = figure("The judge catches the 9B's failures better than the 27B's", 1.6 + 0.75 * len(names))
    rows(ax, names, series, intervals=intervals, xlabel="share of methods")
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_title("Judge v2 with medium effort on the 10 development classes;\nthe thin lines are 95% Wilson "
                 "intervals", fontsize=10, color=INK_2, loc="left")
    legend(fig, [(label, colour) for label, colour, _ in series])
    save(fig, "judge_rates.png")


def full_runs():
    """The gain of each setup with its interval, the repetitions taken together, and the judge
    against the tests."""
    task_ids = harness.class_ids("test")
    setups = list(LIMITS[0][2])
    series, judged = [], []  # judged: the judge's verdicts on first versions in C2, per token limit
    for limit, colour, runs in LIMITS:
        values = []
        for setup, names in runs.items():
            loaded = [analyze.load_run(name, task_ids) for name in names]
            if setup == "C2":
                judged.append((limit.replace(" ", "\n"), colour,
                               [row for results in loaded for row in analyze.judge_rows(results)]))
            first, final, _ = analyze.pooled(names, task_ids)
            d = analyze.difference(first, final)
            values.append((100 * d["diff"], 100 * d["low"], 100 * d["high"]))
        series.append((limit, colour, values))
    fig, ax = figure("The gain after the feedback, with 4000 and with 8000 tokens", 3.6)
    columns(ax, setups, series)
    ax.axhline(0, color=INK_2, linewidth=0.8, zorder=4)
    ax.spines["bottom"].set_visible(False)  # the line of the zero is the base of the bars
    ax.set_ylabel("gain, in points of 251 methods")
    ax.set_title("The three repetitions together; the thin lines are 95% intervals", fontsize=10, color=INK_2,
                 loc="left")
    legend(fig, [(limit, colour) for limit, colour, _ in LIMITS])
    save(fig, "full_differences.png")

    # The judge against the tests, on the first versions; the pilot is the 9B's two pilot runs.
    pilot = [m for run in ("C0-9b", "C0-9b-r2")
             for r in pilot_report.load(ROOT / "runs/judge" / f"{run}-v1-medium", pilot_report.dev_classes()).values()
             for m in r["methods"] if not m.get("auto")]
    sets = ([("pilot", PALE, pilot)] if pilot else []) + judged
    fig, axes = figure("Judge v1 against the tests, on the first versions of C2", 3.8, ncols=2, sharey=True)
    for ax, key, total, title in ((axes[0], "tpr", "n_passing", "passing methods the judge accepts (TPR)"),
                                  (axes[1], "tnr", "n_failing", "failing methods the judge rejects (TNR)")):
        for x, (name, colour, verdicts) in enumerate(sets):
            a = judge.agreement(verdicts)
            low, high = pilot_controls.wilson(round(a[key] * a[total]), a[total])
            column(ax, x, (100 * a[key], 100 * low, 100 * high), colour, 0.5)
        ax.set_xticks(range(len(sets)), [name for name, _, _ in sets], color=INK)
        ax.set_xlim(-0.6, len(sets) - 0.4)
        ax.tick_params(axis="x", length=0)
        ax.grid(axis="x", visible=False)
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_title(title, fontsize=10, color=INK_2, loc="left")
    axes[1].spines["left"].set_visible(False)
    axes[1].tick_params(axis="y", length=0)
    axes[0].set_ylabel("share of the methods, in %")
    save(fig, "full_judge.png")


def runs_compared():
    """Methods passing before and after the feedback, run by run, one panel per token limit. The
    counts lie between 160 and 200 of 251, so each run is a pair of points and not a pair of bars."""
    task_ids = harness.class_ids("test")
    setups = list(COMPARED[0][1])
    fig, axes = figure("Methods passing before and after the feedback, run by run", 5.0, ncols=2, sharey=True,
                       sharex=True)
    places, y = {}, 0.0
    for setup in setups:
        for row in ("repetition 1", "repetition 2", "repetition 3", "first run"):
            places[(setup, row)] = y
            y -= 1
        y -= 0.9
    for ax, (title, runs), colour in zip(axes, COMPARED, (RED, GREY)):
        ax.set_title(title, fontsize=10, color=INK_2, loc="left")
        for setup, names in runs.items():
            earlier = EARLIER.get(title, {}).get(setup)
            for i, name in enumerate(names + ([earlier] if earlier else [])):
                results = analyze.load_run(name, task_ids)
                if len(results) != len(task_ids):
                    continue
                a, b = sum(analyze.first_outcomes(results).values()), sum(analyze.outcomes(results).values())
                y = places[(setup, "first run" if name == earlier else f"repetition {i + 1}")]
                ax.plot([a, b], [y, y], color=colour, linewidth=1.2, zorder=2)
                ax.scatter([a], [y], s=42, facecolor=SURFACE, edgecolor=colour, linewidth=1.4, zorder=3)
                ax.scatter([b], [y], s=42, color=colour, linewidth=0, zorder=4)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.set_xlabel("methods that pass their tests, of 251")
    axes[0].set_yticks(list(places.values()), [row for _, row in places], fontsize=10, color=INK)
    axes[0].set_ylim(min(places.values()) - 0.7, 1.1)
    axes[0].set_xlim(158, 202)
    for setup in setups:
        axes[0].annotate(setup, (0, places[(setup, "repetition 1")] + 0.85), xycoords=("figure fraction", "data"),
                         xytext=(10, 0), textcoords="offset points", va="center", fontsize=10.5, fontweight="bold")
    handles = [plt.Line2D([], [], marker="o", linestyle="", markersize=7, markerfacecolor=SURFACE,
                          markeredgecolor=INK_2, markeredgewidth=1.4),
               plt.Line2D([], [], marker="o", linestyle="", markersize=7, color=INK_2)]
    legend(fig, [("before the feedback", None), ("after the feedback", None)], handles)
    save(fig, "full_runs_compared.png")


def after_rejection():
    """What a rewrite does after a NOT OK: the share of failing methods it fixes and the share of
    passing methods it breaks, with 95% Wilson intervals."""
    task_ids = harness.class_ids("test")
    setups = list(LIMITS[0][2])
    fixed, broken = [], []
    for limit, colour, runs in LIMITS:
        row_fixed, row_broken = [], []
        for names in runs.values():
            c = analyze.rejections([analyze.load_run(name, task_ids) for name in names])
            for values, k, n in ((row_fixed, c["fixed"], c["failing"]), (row_broken, c["broken"], c["passing"])):
                low, high = pilot_controls.wilson(k, n)
                values.append((100 * k / n, 100 * low, 100 * high))
        fixed.append((limit, colour, row_fixed))
        broken.append((limit, colour, row_broken))
    fig, axes = figure("After a NOT OK: methods fixed and methods broken by the rewrite", 3.8, ncols=2, sharey=True)
    for ax, series, title in ((axes[0], fixed, "failing methods that get fixed"),
                              (axes[1], broken, "passing methods that get broken")):
        columns(ax, setups, series)
        ax.set_ylim(0, 50)
        ax.set_title(title, fontsize=10, color=INK_2, loc="left")
    axes[1].spines["left"].set_visible(False)
    axes[1].tick_params(axis="y", length=0)
    axes[0].set_ylabel("share of the rejected methods, in %")
    legend(fig, [(limit, colour) for limit, colour, _ in LIMITS])
    save(fig, "full_after_rejection.png")


def labelled(name):
    """One sheet of our labels: the disagreements between judge v1 and the tests in its runs, and
    for those we labelled the judge's verdict with our consensus label."""
    with (ROOT / "runs/labels" / f"{name}_consensus.csv").open(encoding="utf-8") as f:
        ours = {(r["run"], r["task_id"], r["method_name"]): r["label"] for r in csv.DictReader(f)}
    task_ids, apart = harness.class_ids("all"), {}
    for run in sorted({key[0] for key in ours}):
        reviews = analyze.judge_rows(analyze.load_run(run, task_ids)) or [
            dict(m, task_id=t) for t, r in pilot_report.load(judge.folder(run, "v1", "medium"), task_ids).items()
            for m in r["methods"] if not m.get("auto")]
        apart.update({(run, m["task_id"], m["method_name"]): m["verdict"] for m in reviews
                      if (m["verdict"] == "OK") != bool(m["passed"])})
    return len(apart), [(verdict, ours[key]) for key, verdict in apart.items() if ours.get(key)]


def who_is_right():
    """Our labels of the methods on which judge v1 and the tests disagree, the two sheets together:
    how many times the judge is right, the tests are right, or the docstring does not decide. One
    bar per answer, so each count is read from the same base."""
    pairs = [pair for _, name in LABELLED for pair in labelled(name)[1]]
    sides = ["the judge is right", "the tests are right", "unclear"]
    groups = [("OK", "The judge says OK, the tests fail"), ("NOT OK", "The judge says NOT OK, the tests pass")]
    fig, ax = figure("When the judge and the tests disagree, who is right?", 3.8)
    y, ticks = 0.0, []
    for verdict, heading in groups:
        labels = [label for v, label in pairs if v == verdict]
        judge_right = labels.count("correct" if verdict == "OK" else "wrong")
        counts = [judge_right, len(labels) - judge_right - labels.count("unclear"), labels.count("unclear")]
        ax.annotate(f"{heading} ({len(labels)} methods)", (0, y + 0.85), xycoords=("figure fraction", "data"),
                    xytext=(10, 0), textcoords="offset points", va="center", fontsize=10.5, fontweight="bold")
        for side, n in zip(sides, counts):
            ax.barh(y, n, height=0.62, color=RED if side == sides[0] else GREY, linewidth=0, zorder=2)
            ax.annotate(str(n), (n, y), xytext=(4, 0), textcoords="offset points", va="center", fontsize=10)
            ticks.append((y, side))
            y -= 1
        ax.plot([0, 0], [y + 0.55, y + len(sides) + 0.45], color=INK_2, linewidth=0.8, zorder=3)
        y -= 1.25
    ax.set_yticks([t for t, _ in ticks], [side for _, side in ticks], color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(ticks[-1][0] - 0.55, 1.3)
    ax.set_xlim(0, 15.5)
    ax.set_xticks([])
    ax.grid(visible=False)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_title(f"Our labels of {len(pairs)} methods: two raters, then a consensus", fontsize=10, color=INK_2, loc="left")
    save(fig, "labels_who_is_right.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    task_ids = pilot_report.dev_classes()
    judge_kappa(task_ids)
    judge_claims()
    disagreements()
    setups_first_final(task_ids)
    judge_rates()
    full_runs()
    runs_compared()
    after_rejection()
    who_is_right()


if __name__ == "__main__":
    main()
