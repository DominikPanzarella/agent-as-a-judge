"""Read the saved results of a run: one JSON file per class, in runs/<name>/ or runs/judge/<name>/.

The analysis scripts all read results this way; none of them sends a request.
"""
import json

from paths import RUNS


def load(folder, task_ids):
    """task_id -> the saved result of that class in `folder`, for the classes that have one."""
    out = {}
    for t in task_ids:
        f = folder / f"{t}.json"
        if f.exists():
            out[t] = json.loads(f.read_text(encoding="utf-8"))
    return out


def load_run(name, task_ids):
    """The results of the run runs/<name>, such as C2-9b."""
    return load(RUNS / name, task_ids)
