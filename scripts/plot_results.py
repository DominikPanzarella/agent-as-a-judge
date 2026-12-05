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
(labels_who_is_right.png). The colors are checked for color blindness, and every mark carries its
value.

    .venv/bin/python scripts/plot_results.py
"""
import csv
import json
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import analyze  # noqa: E402
import harness  # noqa: E402
import judge  # noqa: E402
import pilot_controls  # noqa: E402
import pilot_report  # noqa: E402

ROOT = harness.ROOT
OUT = ROOT / "docs/figures"
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK_2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#ffffff"
JUDGES = [("v1", "low"), ("v1", "medium"), ("v2", "low"), ("v2", "medium")]
# The full runs under the two limits of output tokens for the coder. The control is C2 where the
# coder gets the verdict without the judge's reason.
COMPARED = [("4000 tokens, three repetitions", {"C2": [f"C2-9b-4k-r{i}" for i in (1, 2, 3)],
                                                "C3": [f"C3-9b-4k-r{i}" for i in (1, 2, 3)],
                                                "Control": [f"C2n-9b-4k-r{i}" for i in (1, 2, 3)]}),
            ("8000 tokens, three repetitions", {"C2": [f"C2-9b-8k-r{i}" for i in (1, 2, 3)],
                                                "C3": [f"C3-9b-8k-r{i}" for i in (1, 2, 3)],
                                                "Control": [f"C2n-9b-8k-r{i}" for i in (1, 2, 3)]})]
# The first run with 4000 tokens, of 12 November, with its control of 19 November. It came before
# the repetitions and is drawn apart, with hollow points; the totals of the repetitions leave it out.
EARLIER = {COMPARED[0][0]: {"C2": "C2-9b", "C3": "C3-9b", "Control": "C2n-9b"}}
# The sheets of label_sheet.py that have our consensus labels.
LABELLED = [("Pilot, 10 development classes", "pilot_9b"), ("C2 with 4000 tokens, repetition 1", "C2-9b-4k-r1")]

plt.rcParams.update({
    "font.family": ["Helvetica", "Arial", "DejaVu Sans"], "font.size": 11,
    "text.color": INK, "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK,
    "axes.edgecolor": GRID, "axes.facecolor": SURFACE, "figure.facecolor": SURFACE,
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "x", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "legend.frameon": False,
})


def figure(title, subtitle, height):
    fig, ax = plt.subplots(figsize=(8, height), dpi=200)
    fig.text(0.02, 0.97, title, fontsize=14, fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.42 / height, subtitle, fontsize=10.5, color=INK_2, va="top")
    ax.tick_params(axis="y", length=0)
    return fig, ax


def save(fig, name, top, left=0.2):
    fig.subplots_adjust(left=left, right=0.95, top=top, bottom=0.14)
    fig.savefig(OUT / name)
    plt.close(fig)
    print(f"docs/figures/{name}")


def judge_kappa(task_ids):
    with pilot_report.ADJUDICATION.open(encoding="utf-8") as f:
        decided = {(r["task_id"], r["method_name"]): r["who_is_right"] for r in csv.DictReader(f)}
    rows = []
    for version, effort in JUDGES:
        results = pilot_report.load(judge.folder("C0", version, effort), task_ids)
        judged = [dict(m, task_id=t) for t, r in results.items() for m in r["methods"] if not m.get("auto")]
        corrected = []
        for m in judged:
            who = decided.get((m["task_id"], m["method_name"]), "tests")
            if who != "unclear":
                corrected.append(dict(m, passed=bool(m["passed"]) != (who == "judge")))
        rows.append((f"{version}, {effort}", judge.agreement(judged)["kappa"],
                     judge.agreement(corrected)["kappa"]))

    fig, ax = figure("Against our corrected labels the judges agree much more",
                     "Cohen's kappa of each judge on the 38 methods of the pilot; 5 unclear methods "
                     "are left out of the corrected labels", 3.6)
    for y, (name, k_tests, k_labels) in enumerate(reversed(rows)):
        ax.plot([k_tests, k_labels], [y, y], color=GRID, linewidth=3, zorder=1)
        ax.scatter([k_tests], [y], s=90, color=BLUE, edgecolor=SURFACE, linewidth=2, zorder=3,
                   label="against the tests" if y == 0 else None)
        ax.scatter([k_labels], [y], s=90, color=ORANGE, edgecolor=SURFACE, linewidth=2, zorder=3,
                   label="against our corrected labels" if y == 0 else None)
        ax.annotate(f"{k_tests:.2f}", (k_tests, y), xytext=(-12, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=9.5, color=INK_2)
        ax.annotate(f"{k_labels:.2f}", (k_labels, y), xytext=(12, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=9.5, color=INK_2)
    ax.axvline(0, color=INK_2, linewidth=1, linestyle=(0, (3, 3)))
    ax.text(0.01, len(rows) - 0.45, "chance", fontsize=9.5, color=INK_2)
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)])
    ax.set_xlim(-0.3, 0.8)
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_xlabel("Cohen's kappa (0 = chance, 1 = perfect agreement)")
    ax.legend(loc="lower right", fontsize=9.5, ncol=2, bbox_to_anchor=(1.0, 1.0), handletextpad=0.3)
    save(fig, "judge_kappa.png", 0.72)


def judge_claims():
    with (ROOT / "runs/pilot_claims.csv").open(encoding="utf-8") as f:
        claims = list(csv.DictReader(f))
    rows = []
    for version, effort in JUDGES:
        mine = [c for c in claims if f"{version}-{effort}" in c["judges"].split()]
        true = sum(c["true"] == "True" for c in mine)
        rows.append((f"{version}, {effort}", true, len(mine) - true))

    fig, ax = figure("With medium effort every claim we ran was true",
                     "Concrete claims in the NOT OK reasons of each judge, checked by running the code",
                     3.4)
    for y, (name, true, false) in enumerate(reversed(rows)):
        ax.barh(y, true, height=0.5, color=BLUE, edgecolor=SURFACE, linewidth=1.5,
                label="true" if y == 0 else None)
        ax.barh(y, false, left=true, height=0.5, color=ORANGE, edgecolor=SURFACE, linewidth=1.5,
                label="false" if y == 0 else None)
        ax.text(true + false + 0.3, y, f"{true} of {true + false} true", va="center", fontsize=9.5,
                color=INK_2)
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)])
    ax.set_xlim(0, 16)
    ax.set_xlabel("claims")
    ax.legend(loc="lower right", fontsize=9.5, ncol=2, bbox_to_anchor=(1.0, 1.0), handletextpad=0.3)
    save(fig, "judge_claims.png", 0.72)


def disagreements():
    with pilot_report.ADJUDICATION.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    names = {"hidden requirement": "the tests ask for something\nthe docstring does not say",
             "wrong docstring example": "the docstring example\nis wrong",
             "bug the tests miss": "a real bug that\nno test checks",
             "coder bug": "a coder bug that\nthe tests catch",
             "edge case outside the docstring": "an edge case outside\nthe docstring"}
    who_color = {"tests": (BLUE, "the tests are right"), "judge": (ORANGE, "the judge is right"),
                 "unclear": (AQUA, "unclear")}
    counts = Counter((r["category"], r["who_is_right"]) for r in rows)
    order = sorted(counts, key=lambda k: -counts[k])

    fig, ax = figure("Most disagreements are not the judge's fault",
                     f"The {len(rows)} pilot methods on which a judge and the tests disagree, read by hand",
                     3.9)
    seen = set()
    for y, (category, who) in enumerate(reversed(order)):
        color, label = who_color[who]
        ax.barh(y, counts[(category, who)], height=0.5, color=color,
                label=None if who in seen else label)
        seen.add(who)
        ax.text(counts[(category, who)] + 0.08, y, str(counts[(category, who)]), va="center",
                fontsize=9.5, color=INK_2)
    ax.set_yticks(range(len(order)), [names[c] for c, _ in reversed(order)], fontsize=10)
    ax.set_xlim(0, 6)
    ax.set_xticks(range(0, 7))
    ax.set_xlabel("methods")
    handles, labels = ax.get_legend_handles_labels()
    keep = [labels.index(who_color[w][1]) for w in ("tests", "judge", "unclear") if who_color[w][1] in labels]
    ax.legend([handles[i] for i in keep], [labels[i] for i in keep], loc="lower right", fontsize=9.5,
              ncol=3, bbox_to_anchor=(1.0, 1.0), handletextpad=0.3)
    save(fig, "disagreements.png", 0.74, left=0.3)


def setups_first_final(task_ids):
    runs = [("C0, run 1", "C0"), ("C0, run 2", "C0-r2"), ("C2", "C2-v2-medium")]
    rows = []
    for label, name in runs:
        results = pilot_report.load(ROOT / "runs" / name, task_ids)
        methods = [m for r in results.values() for m in r["methods"]]
        first = sum(m.get("passed_first", m["passed"]) for m in methods)
        rows.append((label, first, sum(m["passed"] for m in methods), len(methods)))

    fig, ax = figure("The first versions vary more than the feedback changes them",
                     "Methods passing their tests out of 38, before and after the judge's feedback "
                     "(10 development classes)", 3.6)
    for y, (label, first, final, n) in enumerate(reversed(rows)):
        ax.plot([first, final], [y, y], color=GRID, linewidth=3, zorder=1)
        ax.scatter([first], [y], s=90, color=BLUE, edgecolor=SURFACE, linewidth=2, zorder=3,
                   label="first versions" if y == 0 else None)
        ax.scatter([final], [y], s=90, color=ORANGE, edgecolor=SURFACE, linewidth=2, zorder=4,
                   label="final versions" if y == 0 else None)
        note = "no feedback" if label.startswith("C0") else f"{first} → {final}"
        ax.annotate(note, (max(first, final), y), xytext=(12, 0), textcoords="offset points",
                    va="center", fontsize=9.5, color=INK_2)
    ax.set_yticks(range(len(rows)), [r[0] for r in reversed(rows)])
    ax.set_xlim(20, 38)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.set_xlabel("methods passing (of 38)")
    ax.legend(loc="lower right", fontsize=9.5, ncol=2, bbox_to_anchor=(1.0, 1.0), handletextpad=0.3)
    save(fig, "setups_first_final.png", 0.74)


def judge_rates():
    path = ROOT / "runs/pilot_controls.json"
    if not path.exists():
        print("runs/pilot_controls.json is missing: run scripts/pilot_controls.py first")
        return
    rates = json.loads(path.read_text(encoding="utf-8"))["judge_v2_medium"]
    labels = list(rates)

    fig, ax = figure("The judge catches the 9B's failures better than the 27B's",
                     "Judge v2 with medium effort on the 10 development classes, with 95% Wilson "
                     "intervals", 4.3)
    for y, label in enumerate(reversed(labels)):
        r = rates[label]
        for key, color, dy, name in [("tpr", BLUE, 0.14, "TPR: passing methods called OK"),
                                     ("tnr", ORANGE, -0.14, "TNR: failing methods called NOT OK")]:
            lo, hi = r[f"{key}_ci"]
            ax.plot([lo, hi], [y + dy, y + dy], color=color, linewidth=2, alpha=0.5, zorder=2)
            ax.scatter([r[key]], [y + dy], s=60, color=color, edgecolor=SURFACE, linewidth=1.5,
                       zorder=3, label=name if y == 0 else None)
            ax.text(hi + 0.015, y + dy, f"{r[key]:.2f}", va="center", fontsize=8.5, color=INK_2)
        ax.text(1.1, y, f"{r['n_passing']} passing\n{r['n_failing']} failing", va="center",
                fontsize=8.5, color=INK_2)
    ax.set_yticks(range(len(labels)), list(reversed(labels)))
    ax.set_xlim(0, 1.3)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_xlabel("share of methods")
    ax.legend(loc="lower right", fontsize=9.5, ncol=2, bbox_to_anchor=(1.0, 1.0), handletextpad=0.3)
    save(fig, "judge_rates.png", 0.76, left=0.25)


def full_runs():
    """The gain of each setup with its interval, one panel per token limit, and the judge against
    the tests. Where a setup has repetitions they are taken together, and each one is a grey dot."""
    task_ids = harness.class_ids("test")
    setups = list(COMPARED[0][1])
    height = 1.75 + 0.42 * len(setups)
    fig, axes = plt.subplots(1, len(COMPARED), figsize=(8, height), dpi=200, sharey=True, sharex=True)
    fig.text(0.02, 0.97, "The gain after the feedback, with 4000 and with 8000 tokens", fontsize=14,
             fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.42 / height, "Points of 251 methods, with 95% interval. Grey: each repetition; "
             "hollow: the first run, of November", fontsize=10.5, color=INK_2, va="top")
    ys = dict(zip(setups, range(len(setups))[::-1]))
    judged = []  # the judge's verdicts on first versions in C2, one entry per token limit
    for ax, (title, runs) in zip(axes, COMPARED):
        ax.set_title(title, fontsize=11, fontweight="bold", loc="left", pad=6)
        ax.axvline(0, color=INK_2, linewidth=1, zorder=1)
        for setup, names in runs.items():
            loaded = [analyze.load_run(name, task_ids) for name in names]
            if any(len(results) != len(task_ids) for results in loaded):
                continue
            if setup == "C2":
                judged.append((f"test classes, {title.split(',')[0]}",
                               [row for results in loaded for row in analyze.judge_rows(results)]))
            first, final, _ = analyze.pooled(names, task_ids)
            d, y = analyze.difference(first, final), ys[setup]
            ax.plot([100 * d["low"], 100 * d["high"]], [y, y], color=BLUE, linewidth=2.5, alpha=0.45, zorder=2)
            right = d["high"]  # the label goes to the right of every mark of the row
            if len(names) > 1:
                singles = [analyze.difference(analyze.first_outcomes(r), analyze.outcomes(r))["diff"] for r in loaded]
                ax.scatter([100 * s for s in singles], [y] * len(singles), s=22, color="#8f8e89", zorder=3)
                right = max(right, *singles)
            ax.scatter([100 * d["diff"]], [y], s=85, color=BLUE, edgecolor=SURFACE, linewidth=1.5, zorder=4)
            if setup in EARLIER.get(title, {}):
                r = analyze.load_run(EARLIER[title][setup], task_ids)
                e = analyze.difference(analyze.first_outcomes(r), analyze.outcomes(r))["diff"]
                ax.scatter([100 * e], [y], s=34, facecolor=SURFACE, edgecolor=INK_2, linewidth=1.2, zorder=3)
                right = max(right, e)
            ax.text(100 * right + 0.9, y, f"{100 * d['diff']:+.1f}", va="center", fontsize=10, color=INK)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=9.5)
        ax.set_xlabel("gain after the feedback, in points", fontsize=9.5)
    axes[0].set_yticks(list(ys.values()), list(ys))
    axes[0].set_ylim(-0.6, len(setups) - 0.4)
    axes[0].set_xlim(-6, 17)
    fig.subplots_adjust(left=0.1, right=0.985, top=1 - 1.1 / height, bottom=0.42 / height + 0.06, wspace=0.07)
    fig.savefig(OUT / "full_differences.png")
    plt.close(fig)
    print("docs/figures/full_differences.png")

    # The judge against the tests, on the first versions; the pilot is the 9B's two pilot runs.
    pilot = [m for run in ("C0-9b", "C0-9b-r2")
             for r in pilot_report.load(ROOT / "runs/judge" / f"{run}-v1-medium", pilot_report.dev_classes()).values()
             for m in r["methods"] if not m.get("auto")]
    rates = [("pilot classes", judge.agreement(pilot))] if pilot else []
    rates += [(label, judge.agreement(rows)) for label, rows in judged]
    lower = rates[0][0] == "pilot classes" and all(a["kappa"] < rates[0][1]["kappa"] for _, a in rates[1:])
    height = 1.9 + 0.7 * len(rates)
    fig, ax = figure("On the test classes the judge agrees with the tests less than on the pilot" if lower
                     else "The judge against the tests",
                     "Judge v1 on the first versions of C2, with 95% Wilson intervals", height)
    for y, (label, a) in enumerate(reversed(rates)):
        for key, k, total, color, dy, name in [
                ("tpr", round(a["tpr"] * a["n_passing"]), a["n_passing"], BLUE, 0.14, "TPR: passing methods called OK"),
                ("tnr", round(a["tnr"] * a["n_failing"]), a["n_failing"], ORANGE, -0.14,
                 "TNR: failing methods called NOT OK")]:
            lo, hi = pilot_controls.wilson(k, total)
            ax.plot([lo, hi], [y + dy, y + dy], color=color, linewidth=2, alpha=0.5, zorder=2)
            ax.scatter([a[key]], [y + dy], s=60, color=color, edgecolor=SURFACE, linewidth=1.5, zorder=3,
                       label=name if y == 0 else None)
            ax.text(hi + 0.015, y + dy, f"{a[key]:.2f}", va="center", fontsize=8.5, color=INK_2)
        ax.text(1.1, y, f"kappa {a['kappa']:.2f}\n{a['n']} methods", va="center", fontsize=8.5, color=INK_2)
    ax.set_yticks(range(len(rates)), [r[0] for r in reversed(rates)])
    ax.set_xlim(0, 1.3)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_ylim(-0.6, len(rates) - 0.4)
    ax.set_xlabel("share of methods")
    ax.legend(loc="lower right", fontsize=9.5, ncol=2, bbox_to_anchor=(1.0, 1.0), handletextpad=0.3)
    save(fig, "full_judge.png", 1 - 1.05 / height, left=0.25)


def runs_compared():
    """Methods passing before and after the feedback, run by run, one panel per token limit. The
    shaded bar is the 95% interval of the final count: the first count plus the interval of the gain."""
    task_ids = harness.class_ids("test")
    setups = list(COMPARED[0][1])
    height = 4.3
    fig, axes = plt.subplots(1, len(COMPARED), figsize=(8, height), dpi=200, sharey=True, sharex=True)
    fig.text(0.02, 0.97, "Methods passing before and after the feedback, with 4000 and with 8000 tokens",
             fontsize=13.5, fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.42 / height, "Of 251 methods. Each row is one run: three repetitions per setup, "
             "then the first run of November, hollow", fontsize=10.5, color=INK_2, va="top")
    ys = dict(zip(setups, range(len(setups))[::-1]))
    for ax, (title, runs) in zip(axes, COMPARED):
        ax.set_title(title, fontsize=11, fontweight="bold", loc="left", pad=6)
        for setup, names in runs.items():
            earlier = EARLIER.get(title, {}).get(setup)
            for i, name in enumerate(names + ([earlier] if earlier else [])):
                dy, hollow = 0.33 - 0.22 * i, name == earlier
                results = analyze.load_run(name, task_ids)
                if len(results) != len(task_ids):
                    continue
                first, final = analyze.first_outcomes(results), analyze.outcomes(results)
                d, n = analyze.difference(first, final), len(first)
                a, b, y = sum(first.values()), sum(final.values()), ys[setup] + dy
                ax.plot([a + d["low"] * n, a + d["high"] * n], [y, y], color=ORANGE, linewidth=7, alpha=0.28,
                        solid_capstyle="butt", zorder=1, label="95% interval of the count after")
                ax.plot([a, b], [y, y], color=INK_2, linewidth=1, zorder=2)
                for x, color, z, label in ((a, BLUE, 3, "before the feedback"), (b, ORANGE, 4, "after the feedback")):
                    ax.scatter([x], [y], s=46, facecolor=SURFACE if hollow else color,
                               edgecolor=color if hollow else SURFACE, linewidth=1.3, zorder=z,
                               label=None if hollow else label)
                # the two counts, each in a darker shade of the color of its point
                for text, color, dx in ((str(a), "#1f5fae", 7), ("→", INK_2, 24), (str(b), "#c24e1f", 36)):
                    ax.annotate(text, (a + d["high"] * n, y), xytext=(dx, 0), textcoords="offset points",
                                va="center", fontsize=8.5, color=color,
                                fontweight="normal" if text == "→" else "bold")
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=9.5)
        ax.set_xlabel("methods that pass their tests (of 251)", fontsize=9.5)
    axes[0].set_yticks(list(ys.values()), list(ys))
    axes[0].set_ylim(-0.62, len(setups) - 0.38)
    axes[0].set_xlim(156, 222)
    handles, labels = axes[0].get_legend_handles_labels()
    order = [labels.index(x) for x in ("before the feedback", "after the feedback", "95% interval of the count after")]
    fig.legend([handles[k] for k in order], [labels[k] for k in order], loc="lower center", fontsize=9, ncol=3,
               bbox_to_anchor=(0.54, -0.01), handletextpad=0.4, columnspacing=1.4)
    fig.subplots_adjust(left=0.1, right=0.985, top=1 - 0.95 / height, bottom=0.82 / height, wspace=0.07)
    fig.savefig(OUT / "full_runs_compared.png")
    plt.close(fig)
    print("docs/figures/full_runs_compared.png")


def after_rejection():
    """What a rewrite does after a NOT OK, one panel per token limit: the share of failing methods
    it fixes and the share of passing methods it breaks, with 95% Wilson intervals."""
    task_ids = harness.class_ids("test")
    setups = list(COMPARED[0][1])
    height = 3.5
    fig, axes = plt.subplots(1, len(COMPARED), figsize=(8, height), dpi=200, sharey=True, sharex=True)
    fig.text(0.02, 0.97, "After a NOT OK: methods fixed and methods broken by the rewrite", fontsize=13.5,
             fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.42 / height, "Share of the rejected methods, with 95% Wilson intervals",
             fontsize=10.5, color=INK_2, va="top")
    ys = dict(zip(setups, range(len(setups))[::-1]))
    for ax, (title, runs) in zip(axes, COMPARED):
        ax.set_title(title, fontsize=11, fontweight="bold", loc="left", pad=6)
        for setup, names in runs.items():
            loaded = [analyze.load_run(name, task_ids) for name in names]
            if any(len(results) != len(task_ids) for results in loaded):
                continue
            c = analyze.rejections(loaded)
            for k, n, color, dy, name in [(c["fixed"], c["failing"], AQUA, 0.16, "failing methods that get fixed"),
                                          (c["broken"], c["passing"], ORANGE, -0.16, "passing methods that get broken")]:
                lo, hi = pilot_controls.wilson(k, n)
                y = ys[setup] + dy
                ax.plot([100 * lo, 100 * hi], [y, y], color=color, linewidth=2, alpha=0.5, zorder=2)
                ax.scatter([100 * k / n], [y], s=60, color=color, edgecolor=SURFACE, linewidth=1.5, zorder=3, label=name)
                ax.text(100 * hi + 1.5, y, f"{k} of {n}", va="center", fontsize=8.5, color=INK_2)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=9.5)
        ax.set_xlabel("share of the rejected methods, in %", fontsize=9.5)
    axes[0].set_yticks(list(ys.values()), list(ys))
    axes[0].set_ylim(-0.6, len(setups) - 0.4)
    axes[0].set_xlim(0, 82)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles[:2], labels[:2], loc="lower center", fontsize=9, ncol=2, bbox_to_anchor=(0.54, -0.01),
               handletextpad=0.4, columnspacing=1.4)
    fig.subplots_adjust(left=0.1, right=0.985, top=1 - 0.95 / height, bottom=0.82 / height, wspace=0.07)
    fig.savefig(OUT / "full_after_rejection.png")
    plt.close(fig)
    print("docs/figures/full_after_rejection.png")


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
    """Our labels of the methods on which judge v1 and the tests disagree, one panel per sheet: how
    many times the judge is right, the tests are right, or the docstring does not decide."""
    sides = [("the judge is right", ORANGE, 0.25), ("the tests are right", BLUE, 0), ("unclear", AQUA, -0.25)]
    rows = [("OK", "the judge says OK,\nthe tests fail"), ("NOT OK", "the judge says NOT OK,\nthe tests pass")]
    height = 3.6
    fig, axes = plt.subplots(1, len(LABELLED), figsize=(8, height), dpi=200, sharey=True, sharex=True)
    fig.text(0.02, 0.97, "When the judge and the tests disagree, who is right?", fontsize=13.5,
             fontweight="bold", va="top")
    fig.text(0.02, 0.97 - 0.42 / height, "Our labels of the methods: two raters, then a consensus",
             fontsize=10.5, color=INK_2, va="top")
    for ax, (title, name) in zip(axes, LABELLED):
        total, pairs = labelled(name)
        ax.set_title(f"{title}\n{len(pairs)} of {total} disagreements", fontsize=10.5, fontweight="bold",
                     loc="left", pad=6)
        for y, (verdict, _) in enumerate(reversed(rows)):
            labels = [label for v, label in pairs if v == verdict]
            judge_right = labels.count("correct" if verdict == "OK" else "wrong")
            counts = [judge_right, len(labels) - judge_right - labels.count("unclear"), labels.count("unclear")]
            for (side, color, dy), n in zip(sides, counts):
                ax.barh(y + dy, n, height=0.21, color=color, label=side)
                ax.text(n + 0.15, y + dy, str(n), va="center", fontsize=9, color=INK_2)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=9.5)
        ax.set_xlabel("methods", fontsize=9.5)
    axes[0].set_yticks(range(len(rows)), [text for _, text in reversed(rows)], fontsize=10)
    axes[0].set_ylim(-0.55, len(rows) - 0.45)
    axes[0].set_xlim(0, 10.5)
    axes[0].set_xticks(range(0, 11, 2))
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles[:3], labels[:3], loc="lower center", fontsize=9, ncol=3, bbox_to_anchor=(0.6, -0.01),
               handletextpad=0.4, columnspacing=1.4)
    fig.subplots_adjust(left=0.215, right=0.985, top=1 - 1.15 / height, bottom=0.82 / height, wspace=0.07)
    fig.savefig(OUT / "labels_who_is_right.png")
    plt.close(fig)
    print("docs/figures/labels_who_is_right.png")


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
