# Agent-As-a-Judge

**Can a Judge Agent Make a Coding Agent Better?**
Dominik Panzarella and Daniele Buser, Neural Code Analysis, USI, autumn 2026.

A coding agent writes a Python class one method at a time, and a judge agent reviews each method.
We measure whether the judge's feedback makes the code pass more tests, and how often the judge
is wrong. The tasks come from ClassEval. Neither agent sees the tests: the judge works with the
docstrings and the code written so far, and the tests only give the grade.

The idea is the future work of Agent-as-a-Judge (Zhuge et al., ICML 2025). The full study is in the
[final report](docs/Neural%20Code%20Analysis%20-%20Final%20Project%20Report%20-%20Panzarella%20Buser.pdf);
the steps and the dates are in the [roadmap](docs/roadmap_midway.md).

## Results

- **RQ1, does the feedback improve the code?** By a little, when the coder is in difficulty. With
  4000 output tokens C2 gains 2.9 points of methods passing [+0.4, +5.6]. With 8000 tokens the
  first versions are already good and the gain, 1.6 points [-1.4, +4.5], cannot be told from zero.
- **RQ2, does the judge's memory help?** No. C3 ends 0.5 points below C2 under both limits, and in
  the single repetitions the sign changes.
- **RQ3, how often is the judge wrong?** Less often than the tests say. Its kappa against the tests
  is 0.33 with 4000 tokens and 0.31 with 8000. On 35 disagreements that we labelled by hand the
  judge is right on 22 and the tests on 9. Its weak side is the rejections: it is right on 8 of
  the 18 passing methods it rejects.
- The token limit matters more than the feedback. With 8000 tokens and no feedback about 190 of
  251 methods pass; with 4000 tokens and the feedback 183 do.

![The gain after the feedback, with 4000 and with 8000 tokens](docs/figures/full_differences.png)

The three repetitions added up, 753 methods per row. Fixed and broken are the methods that go
from failing to passing and from passing to failing.

| | Pass before | Pass after | Gain, 95% interval | Fixed | Broken |
|---|---|---|---|---|---|
| 4000 tokens, C2 | 70.0% | 72.9% | +2.9 [+0.4, +5.6] | 41 | 19 |
| 4000 tokens, C3 | 70.3% | 72.4% | +2.1 [0.0, +4.5] | 32 | 16 |
| 4000 tokens, control | 70.8% | 72.0% | +1.2 [-0.6, +2.9] | 27 | 18 |
| 8000 tokens, C2 | 75.8% | 77.4% | +1.6 [-1.4, +4.5] | 34 | 22 |
| 8000 tokens, C3 | 76.0% | 76.9% | +0.9 [-1.7, +3.5] | 29 | 22 |
| 8000 tokens, control | 75.4% | 76.2% | +0.8 [-1.1, +2.6] | 24 | 18 |

A first run with 4000 tokens came before the repetitions and showed 8.4 points for C2 (165 to
186 methods). It was the most favourable of the four runs, so it is reported apart.

![Methods passing before and after the feedback, with 4000 and with 8000 tokens](docs/figures/full_runs_compared.png)

![When the judge and the tests disagree, who is right?](docs/figures/labels_who_is_right.png)

The other charts are in `docs/figures/`. All the runs cost 2.66 $ of the 20 $ available.

## How it works

![Architecture](docs/architecture_base.png)

The judge's memory, with the dashed border, is only in C3.

| Setup | What happens after each method |
|---|---|
| C2 | the judge reviews the method; after a NOT OK the coder gets the reason and rewrites the method once |
| C3 | as C2, and the judge also reads its earlier reviews of the same class, its memory |
| Control | as C2, but after a NOT OK the coder learns the verdict without the reason |

The baseline is inside each setup: the first version of each method, written before any feedback,
against the final one. The control separates the judge's reason from the second attempt. Each
setup ran three times with 4000 and three times with 8000 output tokens for the coder.

- **Data.** 71 of the 100 ClassEval classes, after dropping those that benchmarks+ marks as
  problematic. 10 are development classes; the study uses the other 61, with 251 methods.
- **Coder.** `qwen/qwen3.5-9b` on OpenRouter, with low reasoning effort.
- **Judge.** `gpt-6-luna` on OpenAI, with medium effort and prompt v1. It reads the docstrings and
  the code, runs nothing and never sees the tests. It answers OK or NOT OK with a reason.
- **Labels.** On a sample of the disagreements between judge and tests each of us wrote a label
  apart, then we settled a consensus. The sheets are in `runs/labels/`.

## Quick start

Python 3.13, plus the OpenAI and OpenRouter keys from the course.

```bash
git clone https://github.com/DominikPanzarella/agent-as-a-judge.git
cd agent-as-a-judge
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env          # then write the two keys in .env (git ignores it)
./scripts/download_data.sh    # ClassEval and benchmarks+ -> data/raw/
```

## Usage

Run everything from the repository root. The scripts that call a model accept `--dry-run` (print
the prompt, send nothing) and skip classes already done unless you pass `--force`.

```bash
# prepare and check the classes (outputs are already in data/selection/)
.venv/bin/python scripts/select_classes.py
.venv/bin/python scripts/order_methods.py
.venv/bin/python scripts/harness.py                    # references must pass, stubs must fail

# check the APIs and the budget
.venv/bin/python scripts/check_api.py
.venv/bin/python scripts/budget.py

# the coder alone, qwen3.5-9b with no judge (setup C0 of the pilot) -> runs/C0-9b
.venv/bin/python scripts/coder.py ClassEval_19 ClassEval_55
.venv/bin/python scripts/coder.py --all

# the judge on a finished run: v1 with medium effort by default (v6 and v7 also only read;
# v2 to v5, tried in the pilot, can also run code)
.venv/bin/python scripts/judge.py C0-9b --all

# C2 and C3: coder and judge together (the first run, of 12 November, with 4000 tokens for the coder)
.venv/bin/python scripts/loop.py C2 --name C2-9b --classes test --max-tokens 4000
.venv/bin/python scripts/loop.py C3 --name C3-9b --reuse C2-9b --classes test --max-tokens 4000

# the three repetitions (r1, r2, r3) with 4000 tokens, each with its control without the reason
.venv/bin/python scripts/loop.py C2 --name C2-9b-4k-r1 --classes test --max-tokens 4000
.venv/bin/python scripts/loop.py C3 --name C3-9b-4k-r1 --reuse C2-9b-4k-r1 --classes test --max-tokens 4000
.venv/bin/python scripts/loop.py C2 --no-reason --name C2n-9b-4k-r1 --reuse C2-9b-4k-r1 --classes test --max-tokens 4000

# the three repetitions with 8000 tokens, the default limit
.venv/bin/python scripts/loop.py C2 --name C2-9b-8k-r1 --classes test
.venv/bin/python scripts/loop.py C3 --name C3-9b-8k-r1 --reuse C2-9b-8k-r1 --classes test
.venv/bin/python scripts/loop.py C2 --no-reason --name C2n-9b-8k-r1 --reuse C2-9b-8k-r1 --classes test

# results
.venv/bin/python scripts/pilot_report.py               # tables of the pilot
.venv/bin/python scripts/pilot_controls.py             # resampling control, judge TNR, power
.venv/bin/python scripts/plot_results.py               # charts -> docs/figures/
.venv/bin/python scripts/compare_judges.py             # the judge's prompts on the pilot classes
.venv/bin/python scripts/analyze.py --classes test C2-9b C3-9b
.venv/bin/python scripts/analyze.py --classes test --pool C2-9b-4k C3-9b-4k C2n-9b-4k   # the repetitions together
.venv/bin/python scripts/analyze.py --classes test --pool C2-9b-8k C3-9b-8k C2n-9b-8k
.venv/bin/python scripts/label_sheet.py --score                     # our labels of the pilot against tests and judges
.venv/bin/python scripts/label_sheet.py --run C2-9b-4k-r1 --score   # our labels of 20 disagreements of C2
```

The scripts under results read the saved runs and send no request. `analyze.py` gives the pass
rates before and after the feedback, the judge's TPR and TNR, what a rewrite does after a NOT OK,
the McNemar tests and the bootstrap intervals. `label_sheet.py --score` sets our labels against
the tests and the judges.

The helpers that need neither the data nor a key have unit tests:

```bash
.venv/bin/python -m unittest discover tests
```

## Project layout

```
docs/          the reports, the diagram, the charts (figures/) and the roadmap
scripts/
  paths.py, clients.py, saved_runs.py, stats.py, plot_style.py                 shared modules
  download_data.sh, select_classes.py, order_methods.py, pick_dev_classes.py   data
  harness.py, check_docstring_examples.py, check_field_order.py               checks
  coder.py, judge.py, loop.py, budget.py, check_api.py                         runs
  pilot_report.py, pilot_controls.py, check_claims.py, compare_judges.py,
  label_sheet.py, plot_results.py, analyze.py                                  results
tests/           unit tests of the helpers, with unittest
data/selection/  the kept classes, method order, development classes, weak tests
runs/            one folder per run with a JSON file per class, plus cost_log.csv
runs/labels/     our labels: the cases, the two raters' sheets and the consensus
```

## References and data

- Zhuge et al., "Agent-as-a-Judge: Evaluate Agents with Agents", ICML 2025.
  https://arxiv.org/abs/2410.10934
- Du et al., "ClassEval: A Manually-Crafted Benchmark for Evaluating LLMs on Class-level Code
  Generation", 2023. https://arxiv.org/abs/2308.01861 (data: CC BY-NC 4.0)
- benchmarks+, from "Examining Benchmark Quality in Code Generation".
  https://doi.org/10.5281/zenodo.21031875 (data: CC BY 4.0)

The data sets are not stored here; `scripts/download_data.sh` fetches them.

Course: Neural Code Analysis, USI, Prof. Gabriele Bavota, with Alessandro Giagnorio as teaching
assistant. The course provided the OpenAI project and the OpenRouter key.
