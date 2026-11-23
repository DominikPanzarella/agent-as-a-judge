"""Choose the ClassEval classes we keep.

A class is dropped if benchmarks+ marks one of its methods as problematic, if all its methods are
trivial, or if its reference solution fails in our harness. Output: data/selection/classes.csv,
with the reason for each drop.
"""
import collections
import csv
import json

from paths import AUGMENTED, ROOT
from paths import CLASSES as OUT

HARNESS_EXCLUSIONS = {
    "ClassEval_49": "helper matches_requirements has its own tests but is not a method to write",
}


def main():
    """Mark each class kept or dropped, with the reason, and write classes.csv."""
    methods = [json.loads(line) for line in AUGMENTED.open(encoding="utf-8") if line.strip()]
    by_class = collections.defaultdict(list)
    for m in methods:
        by_class[m["task_id"]].append(m)

    rows = []
    for task_id, ms in sorted(by_class.items(), key=lambda kv: int(kv[0].split("_")[1])):
        problematic = [m for m in ms if m["is_problematic"]]
        n_trivial = sum(bool(m["is_trivial"]) for m in ms)
        if problematic:
            issues = sorted({i for m in problematic for i in m["issues_found"]})
            names = ", ".join(m["method_name"] for m in problematic)
            reason = f"problematic: {names} ({'; '.join(issues)})"
        elif n_trivial == len(ms):
            reason = "all methods trivial"
        elif task_id in HARNESS_EXCLUSIONS:
            reason = HARNESS_EXCLUSIONS[task_id]
        else:
            reason = ""
        rows.append({
            "task_id": task_id,
            "class_name": ms[0]["class_name"],
            "n_methods": len(ms),
            "n_trivial": n_trivial,
            "n_problematic": len(problematic),
            "kept": int(not reason),
            "reason": reason,
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    kept = [r for r in rows if r["kept"]]
    print(f"kept {len(kept)} of {len(rows)} classes, {sum(r['n_methods'] for r in kept)} methods -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
