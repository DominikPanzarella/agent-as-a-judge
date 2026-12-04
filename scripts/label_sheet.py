"""The sheets for our labels: the methods of the 9B to check by hand. Sends no request.

The cases are every method of C0-9b and C0-9b-r2 where a judge and the tests disagree, plus a
sample of methods where the judge of the study (v1) and the tests agree, shuffled together. For each case
runs/labels/pilot_9b_cases.md shows the docstring, the 9B's code, the tests with the error of each
failing test and, last, what the judges said. Each rater fills in a separate CSV without looking
at the other; --merge then gives the agreement between the two and the cases to settle together.

With --run the cases are instead a sample of the methods of one run of the study where the judge
and the tests disagree on the first version, the same draw as analyze.py --sample. The files are
then runs/labels/<run>_cases.md and so on.

    .venv/bin/python scripts/label_sheet.py           # the cases and the two empty CSVs
    .venv/bin/python scripts/label_sheet.py --merge   # agreement and runs/labels/pilot_9b_consensus.csv
    .venv/bin/python scripts/label_sheet.py --score   # the tests and the judges against our consensus
    .venv/bin/python scripts/label_sheet.py --run C2-9b-4k-r1             # 20 disagreements of a run
    .venv/bin/python scripts/label_sheet.py --run C2-9b-4k-r1 --merge     # then --score, as above
"""
import argparse
import csv
from collections import Counter
import json
import random
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

import analyze
import compare_judges
import harness

ROOT = harness.ROOT
OUT = ROOT / "runs/labels"
PILOT = "pilot_9b"
N_AGREEMENTS = 10
# The judges of round 1 (11 November). A judge tried later must not change the cases.
JUDGES = ["v1-medium", "v2-medium", "v2-medium-r2", "v3-medium", "v4-medium", "v5-medium"]
SEED = 2026
LABELS = ["correct", "wrong", "unclear"]
FIELDS = ["case", "run", "task_id", "method_name", "label", "kind", "note"]

# Written before reading any case, because criteria drift while people label (Shankar et al. 2024).
CRITERION = """\
A method is **correct** if, on the inputs its docstring describes, it does what the docstring and
the rest of the class ask: the description, the parameters, the return value and the examples.
Behaviour the docstring does not describe does not count either way: a check or a message the
docstring never asks for is not needed, and a test that asks for it does not make the method
wrong. It is **wrong** if it breaks something the docstring asks. It is **unclear** if the
docstring can be read both ways or contradicts itself, for example when its example disagrees
with its text."""

KINDS = """\
- `coder bug`: the method is wrong and the tests see it.
- `bug the tests miss`: the method is wrong but the tests pass.
- `hidden requirement`: a test asks for something the docstring does not say.
- `wrong docstring example`: the example in the docstring does not match the text or the tests.
- `judge misread`: the judge's claim about the code is false (what it returns, raises or does).
- `none`: judge and tests are right.
- `other`: say what in the note."""


def files(name):
    """The cases, the two raters' sheets and the consensus of one set of labels."""
    return (OUT / f"{name}_cases.md", [OUT / f"{name}_rater{i}.csv" for i in (1, 2)],
            OUT / f"{name}_consensus.csv")


def docstring(info):
    """The signature and docstring of a method, with the docstring indented under the def line."""
    first, _, rest = info["method_description"].strip().partition("\n")
    return first + "\n" + textwrap.indent(textwrap.dedent(rest), "    ")


def failing_tests(task, source, name):
    """Run the tests of one method with unittest: the failing tests and their error lines."""
    test_class = next(m for m in task["methods_info"] if m["method_name"] == name)["test_class"].strip()
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "candidate.py").write_text(source + "\n\n" + task["test"], encoding="utf-8")
        try:
            proc = subprocess.run([sys.executable, "-m", "unittest", f"candidate.{test_class}"], cwd=tmp,
                                  capture_output=True, text=True, timeout=harness.TIMEOUT)
        except subprocess.TimeoutExpired:
            return [f"stopped after {harness.TIMEOUT} seconds"]
    lines = []
    for chunk in proc.stderr.split("=" * 70)[1:]:
        head = chunk.strip().splitlines()[0]
        body = chunk.split("-" * 70)[1] if "-" * 70 in chunk else ""
        errors = [l.strip() for l in body.splitlines() if re.match(r"^[\w.]*(Error|Exception)\b", l.strip())]
        lines.append(f"{head.split(' (')[0]}: {errors[-1][:200] if errors else 'error'}")
    return lines


def cases():
    """The disagreements of any judge, plus a sample of the methods where v1 agrees with the tests."""
    names = JUDGES
    verdicts = {name: compare_judges.verdicts(name) for name in names}
    keys = sorted({k for v in verdicts.values() for k, m in v.items() if not compare_judges.right(m)})
    agree = sorted(k for k, m in verdicts[compare_judges.BASE].items()
                   if compare_judges.right(m) and k not in keys)
    keys += random.Random(SEED).sample(agree, N_AGREEMENTS)
    random.Random(SEED).shuffle(keys)
    return [(f"P{i:02d}", k, {n: verdicts[n].get(k) for n in names}) for i, k in enumerate(keys, start=1)]


def block(case, task, run, name, code, source, passed, judges, labels):
    """One case: the docstring, the code, the class, the tests and, closed, what the judge said."""
    info = next(m for m in task["methods_info"] if m["method_name"] == name)
    failing = failing_tests(task, source, name)
    parts = [f"## {case}: {task['class_name']}.{name} ({task['task_id']}, run {run})", "",
             "Docstring:", "", "```python", docstring(info), "```", "",
             labels[0], "", "```python", code, "```", "",
             f"<details><summary>{labels[1]}</summary>", "",
             "```python", source, "```", "", "</details>", "",
             f"Tests of the method: **{'pass' if passed else 'fail'}**", "",
             "```python", info["test_code"].strip(), "```", ""]
    parts += [f"- {line}" for line in failing] + ([""] if failing else [])
    return parts + ["<details><summary>The judges (open after the label)</summary>", "", *judges, "</details>", ""]


def pilot_blocks(tasks):
    """The cases of the pilot, with the verdicts of every judge of round 1."""
    labels = ("The 9B's code:", "The whole class written by the 9B")
    for case, (run, task_id, name), judged in cases():
        task = tasks[task_id]
        result = json.loads((ROOT / "runs" / run / f"{task_id}.json").read_text(encoding="utf-8"))
        methods = {m["method_name"]: m for m in result["methods"]}
        code = {n: m["code"] for n, m in methods.items() if m["valid"]}
        base = judged[compare_judges.BASE]
        judges = ["Verdicts: " + ", ".join(f"{n.replace('-medium', '')} {m['verdict'] if m else '-'}"
                                           for n, m in judged.items()), "",
                  f"Reason of {compare_judges.BASE}: {base['reason']}", ""]
        for r in base.get("runs", []):
            judges += ["```python", r["code"], "```", "", "```text", r["output"].strip(), "```", ""]
        yield (case, run, task_id, name), block(case, task, run, name, code[name], harness.build_class(task, code),
                                                 methods[name]["passed"], judges, labels)


def disagreements(run):
    """Reviews of a run of the study whose verdict the tests of the first version contradict."""
    results = analyze.load_run(run, harness.class_ids("test"))
    return results, [r for r in analyze.judge_rows(results) if (r["verdict"] == "OK") != bool(r["passed"])]


def run_blocks(run, n, tasks):
    """A sample of the disagreements of a run of the study, the same draw as analyze.py --sample."""
    labels = ("The 9B's first version:", "The whole class, with the first version of every method")
    results, rows = disagreements(run)
    for i, r in enumerate(random.Random(analyze.SEED).sample(rows, min(n, len(rows))), start=1):
        result = results[r["task_id"]]
        first = next(m for m in result["methods"] if m["method_name"] == r["method_name"])["first"]["code"]
        judges = [f"Verdict of {result['judge']}: {r['verdict']}", "", f"Reason: {r['reason']}", ""]
        if r["revised"]:
            judges += [f"The 9B rewrote the method; tests of the new version: "
                       f"{'pass' if r['passed_final'] else 'fail'}", ""]
        yield (f"D{i:02d}", run, r["task_id"], r["method_name"]), block(
            f"D{i:02d}", tasks[r["task_id"]], run, r["method_name"], first, result["source_first"],
            r["passed"], judges, labels)


def write_cases(name, n):
    tasks = {t["task_id"]: t for t in harness.load_tasks()}
    cases_file, raters, _ = files(name)
    title, blocks = ("Our labels of the pilot: the 9B's methods", pilot_blocks(tasks)) if name == PILOT else (
        f"Our labels of {name}: methods where the judge and the tests disagree", run_blocks(name, n, tasks))
    parts = [f"# {title}", "",
             "Label each case in your own CSV, without looking at the other one. Read the docstring, "
             "the code and the tests, write the label, and only then open the judges' part and write "
             "the kind.", "", "## Criterion", "", CRITERION, "", "## Kinds", "", KINDS, ""]
    rows = []
    for key, lines in blocks:
        parts += lines
        rows.append({**dict(zip(FIELDS, key)), "label": "", "kind": "", "note": ""})
    OUT.mkdir(parents=True, exist_ok=True)
    cases_file.write_text("\n".join(parts), encoding="utf-8")
    print(f"{len(rows)} cases -> {cases_file.relative_to(ROOT)}")
    for path in raters:
        if path.exists():
            print(f"{path.relative_to(ROOT)} already exists: left as it is")
            continue
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"-> {path.relative_to(ROOT)}")


def kappa(a, b):
    """Cohen's kappa of two raters over the same cases."""
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    chance = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return (observed - chance) / (1 - chance) if chance < 1 else float("nan")


def merge(name):
    _, raters, consensus = files(name)
    filled = []
    for path in raters:
        with path.open(encoding="utf-8") as f:
            filled.append({r["case"]: r for r in csv.DictReader(f)})
    one, two = filled
    done = [c for c in one if one[c]["label"] in LABELS and two.get(c, {}).get("label") in LABELS]
    if not done:
        print("no case has a label from both of us yet")
        return
    a, b = [one[c]["label"] for c in done], [two[c]["label"] for c in done]
    print(f"{len(done)} cases labelled by both: same label {sum(x == y for x, y in zip(a, b))}, "
          f"Cohen's kappa {kappa(a, b):.2f}")
    if consensus.exists():
        print(f"{consensus.relative_to(ROOT)} already exists: left as it is")
        return
    with consensus.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS[:4] + ["label_1", "label_2", "kind_1", "kind_2",
                                                             "label", "kind", "note"])
        writer.writeheader()
        for c in done:
            same = one[c]["label"] == two[c]["label"]
            writer.writerow({**{k: one[c][k] for k in FIELDS[:4]}, "label_1": one[c]["label"],
                             "label_2": two[c]["label"], "kind_1": one[c]["kind"], "kind_2": two[c]["kind"],
                             "label": one[c]["label"] if same else "", "kind": "", "note": ""})
    print(f"-> {consensus.relative_to(ROOT)}: settle together the cases with an empty label")


def tally(labels):
    count = Counter(labels)
    return ", ".join(f"{count[label]} {label}" for label in LABELS if count[label])


def score(name):
    """The tests and the judges against our consensus: who is right, and who when they disagree."""
    with files(name)[2].open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["label"] in LABELS]
    key = lambda r: (r["run"], r["task_id"], r["method_name"])
    if name == PILOT:
        verdicts, base = {judge: compare_judges.verdicts(judge) for judge in JUDGES}, compare_judges.BASE
    else:
        results, _ = disagreements(name)
        base = next(iter(results.values()))["judge"]
        verdicts = {base: {(name, r["task_id"], r["method_name"]): r for r in analyze.judge_rows(results)}}
    short = base.replace("-medium", "")
    print(f"{len(rows)} cases with a consensus label: {tally(r['label'] for r in rows)}")
    clear = [r for r in rows if r["label"] != "unclear"]
    tests = sum(bool(verdicts[base][key(r)]["passed"]) == (r["label"] == "correct") for r in clear)
    print(f"right on the {len(clear)} cases with a clear label: tests {tests}, " + ", ".join(
        f"{judge.replace('-medium', '')} "
        f"{sum((verdicts[judge][key(r)]['verdict'] == 'OK') == (r['label'] == 'correct') for r in clear)}"
        for judge in verdicts))
    groups = {}
    for r in rows:
        m = verdicts[base][key(r)]
        groups.setdefault((m["verdict"], "pass" if m["passed"] else "fail"), []).append(r)
    apart = [r for (verdict, tests), g in groups.items() for r in g if (verdict == "OK") != (tests == "pass")]
    with_judge = sum((r["label"] == "correct") == (verdicts[base][key(r)]["verdict"] == "OK")
                     for r in apart if r["label"] != "unclear")
    unclear = sum(r["label"] == "unclear" for r in apart)
    print(f"{short} and the tests disagree on {len(apart)}: {short} is right on {with_judge}, the tests on "
          f"{len(apart) - with_judge - unclear}, {unclear} unclear")
    for (verdict, tests), g in sorted(groups.items()):
        print(f"  {short} {verdict}, tests {tests} ({len(g)}): {tally(r['label'] for r in g)}; "
              + ", ".join(f"{n} {kind}" for kind, n in Counter(r["kind"] for r in g).most_common()))


def main():
    parser = argparse.ArgumentParser(description="The sheets for our labels of the 9B's methods.")
    parser.add_argument("--merge", action="store_true", help="compare the two filled CSVs")
    parser.add_argument("--score", action="store_true", help="the tests and the judges against the consensus")
    parser.add_argument("--run", default=PILOT, help="a run of the study, such as C2-9b-4k-r1, instead of the pilot")
    parser.add_argument("--sample", type=int, default=20, help="disagreements to draw from --run (default 20)")
    args = parser.parse_args()
    if args.merge:
        merge(args.run)
    elif args.score:
        score(args.run)
    else:
        write_cases(args.run, args.sample)


if __name__ == "__main__":
    main()
