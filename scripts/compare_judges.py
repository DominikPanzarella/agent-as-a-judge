"""The prompt variants of the judge on the pilot classes, from saved verdicts. Sends no request.

Every judge found in runs/judge for both pilot runs of the 9B (C0-9b and C0-9b-r2) is compared
with the tests: TPR, TNR, kappa and cost. Each judge is also compared with the judge of the study
(v1; --base names another one) on the same methods: how many methods only one of the two gets
right, with an exact McNemar test. A repeat (tag r2) shows how much a judge changes on its own,
the noise a variant has to beat. For a judge that gives a confidence, it also says whether the
confidence is lower on the verdicts the tests contradict. Disagreements with the tests go to
runs/judge_variants_disagreements.csv, to read by hand; the chart goes to
docs/figures/judge_variants.png.

    .venv/bin/python scripts/compare_judges.py
    .venv/bin/python scripts/compare_judges.py --base v2-medium    # the comparison of 11 November
"""
import argparse
import csv

from scipy.stats import binomtest

import harness
import judge
import pilot_report
import plot_results as plot

ROOT = harness.ROOT
RUNS = ["C0-9b", "C0-9b-r2"]
BASE = "v1-medium"  # the judge of the study
DISAGREEMENTS = ROOT / "runs/judge_variants_disagreements.csv"


def test_methods():
    """Methods of the 61 test classes, for the cost of one pass of the judge in the study."""
    dev = set(pilot_report.dev_classes())
    with (ROOT / "data/selection/method_order.csv").open(encoding="utf-8") as f:
        return sum(r["task_id"] not in dev for r in csv.DictReader(f))


def judges():
    """Names such as v2-medium or v2-medium-r2 that have verdicts for both runs."""
    found = {}
    for run in RUNS:
        for d in (ROOT / "runs/judge").glob(f"{run}-v*"):
            found.setdefault(d.name[len(run) + 1:], set()).add(run)
    return sorted(name for name, runs in found.items() if runs == set(RUNS))


def verdicts(name):
    out = {}
    for run in RUNS:
        for t, r in pilot_report.load(ROOT / "runs/judge" / f"{run}-{name}", pilot_report.dev_classes()).items():
            for m in r["methods"]:
                if not m.get("auto") and m["verdict"] in ("OK", "NOT OK"):
                    out[(run, t, m["method_name"])] = m
    return out


def right(m):
    return (m["verdict"] == "OK") == bool(m["passed"])


def confidence(name, v):
    """Is the judge less sure of the verdicts the tests contradict? Printed only if it gave a confidence."""
    scored = [(m["confidence"], right(m)) for m in v.values() if m.get("confidence") is not None]
    good, bad = [c for c, r in scored if r], [c for c, r in scored if not r]
    if not good or not bad:
        return
    pairs = [(g > b) + 0.5 * (g == b) for g in good for b in bad]
    again = [m for m in v.values() if len(m.get("looks", [])) > 1]
    changed = sum(m["looks"][0]["verdict"] != m["verdict"] for m in again)
    print(f"  {name}: confidence {min(good + bad)} to {max(good + bad)}; mean {sum(good) / len(good):.0f} on the "
          f"{len(good)} verdicts the tests confirm, {sum(bad) / len(bad):.0f} on the {len(bad)} they contradict; "
          f"the confirmed one has the higher confidence in {sum(pairs) / len(pairs):.0%} of the pairs (50% is chance)"
          + (f"; looked again at {len(again)} methods, {changed} verdicts changed" if again else ""))


def chart(rows):
    """Kappa, TPR and TNR of every prompt, one panel each, as bars from zero with their value."""
    low, high = min(r["kappa"] for r in rows), max(r["kappa"] for r in rows)
    fig, axes = plot.figure(f"Every prompt of the judge has a kappa between {low:.2f} and {high:.2f}",
                            1.3 + 0.36 * len(rows), ncols=3, sharey=True)
    names = [r["judge"] for r in rows]
    for ax, key, title in ((axes[0], "kappa", "Cohen's kappa against the tests"),
                           (axes[1], "tpr", "TPR: passing methods called OK"),
                           (axes[2], "tnr", "TNR: failing methods called NOT OK")):
        plot.rows(ax, names, [(title, plot.BLUE if key == "kappa" else plot.PALE_BLUE, [r[key] for r in rows])],
                  label=lambda v: f"{v:.2f}")
        ax.set_xlim(0, 1.15)
        ax.set_title(title, fontsize=10, color=plot.INK_2, loc="left")
    plot.OUT.mkdir(parents=True, exist_ok=True)
    plot.save(fig, "judge_variants.png")


def main():
    parser = argparse.ArgumentParser(description="The prompt variants of the judge on the pilot classes.")
    parser.add_argument("--base", default=BASE, help="the judge every other one is compared with")
    base_name = parser.parse_args().base
    names = judges()
    if base_name not in names:
        print(f"no verdicts of {base_name} for {', '.join(RUNS)}")
        return
    base, n_test = verdicts(base_name), test_methods()
    print(f"Judges on the 9B's methods of {' and '.join(RUNS)}, against the tests")
    print(f"  {'judge':<14} {'methods':>7} {'TPR':>5} {'TNR':>5} {'kappa':>6} {'runs/m':>7} {'$/method':>9} "
          f"{f'$ for {n_test}':>10}   vs {base_name}: only it right / only {base_name} right, McNemar p")
    rows, wrong = [], []
    for name in names:
        v = verdicts(name)
        a = judge.agreement(list(v.values()))
        cost = sum(m.get("cost") or 0 for m in v.values()) / len(v)
        runs = sum(m.get("n_runs", 0) for m in v.values()) / len(v)
        common = [k for k in v if k in base]
        only_it = sum(right(v[k]) and not right(base[k]) for k in common)
        only_base = sum(right(base[k]) and not right(v[k]) for k in common)
        p = binomtest(min(only_it, only_base), only_it + only_base).pvalue if only_it + only_base else 1.0
        versus = "" if name == base_name else f"{only_it:>3} / {only_base:<3} p = {p:.2f}"
        print(f"  {name:<14} {a['n']:>7} {a['tpr']:>5.2f} {a['tnr']:>5.2f} {a['kappa']:>6.2f} {runs:>7.1f} "
              f"{cost:>9.5f} {cost * n_test:>10.3f}   {versus}")
        rows.append({"judge": name, **a})
        wrong += [{"judge": name, "run": run, "task_id": t, "method_name": n, "verdict": m["verdict"],
                   "tests": "pass" if m["passed"] else "fail", "n_runs": m.get("n_runs", 0), "reason": m["reason"]}
                  for (run, t, n), m in v.items() if not right(m)]
    with DISAGREEMENTS.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(wrong[0]))
        writer.writeheader()
        writer.writerows(wrong)
    print(f"  {len(wrong)} disagreements with the tests -> {DISAGREEMENTS.relative_to(ROOT)}")
    per_method = {}
    for w in wrong:
        per_method.setdefault((w["run"], w["task_id"], w["method_name"]), set()).add(w["judge"])
    shared = sorted(k for k, js in per_method.items() if len(js) == len(names))
    print(f"  {len(shared)} of {len(per_method)} methods with a disagreement are wrong for every judge:")
    for run, t, n in shared:
        print(f"    {run} {t}.{n}")
    for name in names:
        confidence(name, verdicts(name))
    chart(rows)


if __name__ == "__main__":
    main()
