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

The look of the charts, after the Visual Analytics course, is in plot_style.py. In the charts of
the full runs red is 4000 tokens and grey is 8000.

    .venv/bin/python scripts/plot_results.py
"""
import csv
import json
from collections import Counter

import analyze
import compare_judges
import harness
import judge
import pilot_report
import saved_runs
import stats
from paths import JUDGE_RUNS, RUNS
from plot_style import INK, INK_2, OUT, PALE, RED, GREY, SURFACE, column, columns, figure, legend, plt, rows, save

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


def judge_kappa(task_ids):
    decided = pilot_report.adjudication()
    names, k_tests, k_labels = [], [], []
    for version, effort in pilot_report.PILOT_JUDGES:
        results = saved_runs.load(judge.folder("C0", version, effort), task_ids)
        judged = [m for r in results.values() for m in r["methods"] if not m.get("auto")]
        names.append(f"{version}, {effort}")
        k_tests.append(stats.agreement(judged)["kappa"])
        k_labels.append(stats.agreement(pilot_report.corrected(results, decided))["kappa"])

    fig, ax = figure("Against our corrected labels the judges agree much more", 3.4)
    series = [("against the tests", GREY, k_tests), ("against our corrected labels", RED, k_labels)]
    rows(ax, names, series, label=lambda v: f"{v:.2f}")
    ax.set_xlim(min(0, *k_tests, *k_labels) - 0.08, 1)
    ax.set_title("Cohen's kappa of each judge on the 38 methods of the pilot\n(0 is chance, 1 is full agreement)",
                 fontsize=10, color=INK_2, loc="left")
    legend(fig, [(label, colour) for label, colour, _ in series])
    save(fig, "judge_kappa.png")


def judge_claims():
    with (RUNS / "pilot_claims.csv").open(encoding="utf-8") as f:
        claims = list(csv.DictReader(f))
    names, true, false = [], [], []
    for version, effort in pilot_report.PILOT_JUDGES:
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
        results = saved_runs.load(RUNS / name, task_ids)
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
    path = RUNS / "pilot_controls.json"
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
            loaded = [saved_runs.load_run(name, task_ids) for name in names]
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
    pilot = [m for run in compare_judges.PILOT_RUNS
             for r in saved_runs.load(JUDGE_RUNS / f"{run}-v1-medium", harness.dev_class_ids()).values()
             for m in r["methods"] if not m.get("auto")]
    sets = ([("pilot", PALE, pilot)] if pilot else []) + judged
    fig, axes = figure("Judge v1 against the tests, on the first versions of C2", 3.8, ncols=2, sharey=True)
    for ax, key, total, title in ((axes[0], "tpr", "n_passing", "passing methods the judge accepts (TPR)"),
                                  (axes[1], "tnr", "n_failing", "failing methods the judge rejects (TNR)")):
        for x, (name, colour, verdicts) in enumerate(sets):
            a = stats.agreement(verdicts)
            low, high = stats.wilson(round(a[key] * a[total]), a[total])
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
                results = saved_runs.load_run(name, task_ids)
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
            c = analyze.rejections([saved_runs.load_run(name, task_ids) for name in names])
            for values, k, n in ((row_fixed, c["fixed"], c["failing"]), (row_broken, c["broken"], c["passing"])):
                low, high = stats.wilson(k, n)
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
    with (RUNS / "labels" / f"{name}_consensus.csv").open(encoding="utf-8") as f:
        ours = {(r["run"], r["task_id"], r["method_name"]): r["label"] for r in csv.DictReader(f)}
    task_ids, apart = harness.class_ids("all"), {}
    for run in sorted({key[0] for key in ours}):
        reviews = analyze.judge_rows(saved_runs.load_run(run, task_ids)) or [
            dict(m, task_id=t) for t, r in saved_runs.load(judge.folder(run, "v1", "medium"), task_ids).items()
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
    ax.set_title(f"Our labels of {len(pairs)} methods: two raters, then a consensus", fontsize=10, color=INK_2,
                 loc="left")
    save(fig, "labels_who_is_right.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    task_ids = harness.dev_class_ids()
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
