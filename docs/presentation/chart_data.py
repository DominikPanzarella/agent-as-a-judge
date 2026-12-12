"""The numbers of the deck's charts, from the code of scripts/plot_results.py: the same runs, the
same functions, so the slides show what docs/figures shows. Writes chart_data.json next to it.

    python3 docs/presentation/chart_data.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "scripts"))

import analyze  # noqa: E402
import compare_judges  # noqa: E402
import harness  # noqa: E402
import plot_results as pr  # noqa: E402
import saved_runs  # noqa: E402
import stats  # noqa: E402
from paths import JUDGE_RUNS  # noqa: E402


def pct(k, n):
    low, high = stats.wilson(k, n)
    return [100 * k / n, 100 * low, 100 * high]


def main():
    task_ids = harness.class_ids("test")
    limits = [(limit, runs) for limit, _, runs in pr.LIMITS]
    out = {"setups": list(limits[0][1]), "limits": [limit for limit, _ in limits]}

    # full_differences.png: the gain of each setup, repetitions pooled, with its 95% interval.
    out["gain"] = {}
    for limit, runs in limits:
        for setup, names in runs.items():
            first, final, _ = analyze.pooled(names, task_ids)
            d = analyze.difference(first, final)
            out["gain"].setdefault(setup, []).append([100 * d["diff"], 100 * d["low"], 100 * d["high"]])

    # full_runs_compared.png: methods passing before and after, run by run.
    out["runs"] = {}
    for title, runs in pr.COMPARED:
        panel = out["runs"].setdefault(title.split(",")[0], {})
        for setup, names in runs.items():
            earlier = pr.EARLIER.get(title, {}).get(setup)
            rows = []
            for i, name in enumerate(names + ([earlier] if earlier else [])):
                results = saved_runs.load_run(name, task_ids)
                if len(results) != len(task_ids):
                    continue
                rows.append(["first run" if name == earlier else f"repetition {i + 1}",
                             sum(analyze.first_outcomes(results).values()), sum(analyze.outcomes(results).values())])
            panel[setup] = rows

    # full_after_rejection.png: after a NOT OK, failing methods fixed and passing methods broken.
    out["fixed"], out["broken"] = {}, {}
    for limit, runs in limits:
        for setup, names in runs.items():
            c = analyze.rejections([saved_runs.load_run(name, task_ids) for name in names])
            out["fixed"].setdefault(setup, []).append(pct(c["fixed"], c["failing"]) + [c["fixed"], c["failing"]])
            out["broken"].setdefault(setup, []).append(pct(c["broken"], c["passing"]) + [c["broken"], c["passing"]])

    # full_judge.png: judge v1 against the tests on the first versions of C2, and on the pilot.
    pilot = [m for run in compare_judges.PILOT_RUNS
             for r in saved_runs.load(JUDGE_RUNS / f"{run}-v1-medium", harness.dev_class_ids()).values()
             for m in r["methods"] if not m.get("auto")]
    sets = [("pilot", pilot)] + [(limit, [row for name in runs["C2"]
                                          for row in analyze.judge_rows(saved_runs.load_run(name, task_ids))])
                                 for limit, runs in limits]
    out["judge"] = {}
    for name, verdicts in sets:
        a = stats.agreement(verdicts)
        out["judge"][name] = {key: pct(round(a[key] * a[total]), a[total])
                              for key, total in (("tpr", "n_passing"), ("tnr", "n_failing"))}
        out["judge"][name]["kappa"] = a.get("kappa")

    # labels_who_is_right.png: our consensus labels where judge v1 and the tests disagree.
    pairs = [pair for _, name in pr.LABELLED for pair in pr.labelled(name)[1]]
    out["who"] = []
    for verdict, heading in (("OK", "The judge says OK, the tests fail"),
                             ("NOT OK", "The judge says NOT OK, the tests pass")):
        labels = [label for v, label in pairs if v == verdict]
        right = labels.count("correct" if verdict == "OK" else "wrong")
        out["who"].append([heading, len(labels),
                           [right, len(labels) - right - labels.count("unclear"), labels.count("unclear")]])

    (HERE / "chart_data.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
