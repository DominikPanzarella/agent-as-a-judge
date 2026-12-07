# Agent-As-a-Judge

**Project: Can a Judge Agent Make a Coding Agent Better?**
Dominik Panzarella and Daniele Buser, Neural Code Analysis, USI, autumn 2026.

A coding agent writes a Python class one method at a time, and a judge agent reviews each method.
We measure whether the judge's feedback makes the code pass more tests, and how often the judge
is wrong. The tasks come from ClassEval. Neither agent sees the tests: the judge works with the
docstrings and the code written so far, and the tests only give the grade.

In short: the judge's feedback adds about 3 points of methods passing when the coder has 4000
output tokens, and nothing we can tell from zero when it has 8000 and its first versions are
already good. The judge's reason fixes more failing methods than the bare verdict, yet over three
repetitions the two setups end close. The judge's memory changes nothing we can measure. We
labelled by hand 35 methods on which the judge and the tests disagree: the judge is right on 22
and the tests on 9, so the tests understate the judge. Its weak side is the rejections, since 6
of the 18 passing methods it rejects are correct. The numbers are in
[Results](#6-results).

## Contents

1. [Idea](#1-idea)
2. [How it works](#2-how-it-works)
3. [Quick start](#3-quick-start)
4. [Usage](#4-usage)
5. [Project layout](#5-project-layout)
6. [Results](#6-results)
7. [References and data](#7-references-and-data)

## 1. Idea

Agent-as-a-Judge (Zhuge et al., ICML 2025) uses an agent to judge another agent step by step. Its
future work suggests using the judge's verdicts as feedback during the work, and letting judge and
worker improve each other (a "flywheel"). We test both ideas on tasks with real tests:

- RQ1: Does the judge's feedback after every method make the coder write better code?
- RQ2: If the judge remembers its earlier reviews of the class, does the code get better?
- RQ3: How often is the judge wrong inside the loop?

## 2. How it works

![Architecture](docs/architecture_base.png)

The judge's memory, with the dashed border, is only in C3.

Every setup has a coder and a judge:

| Setup | What happens after each method |
|---|---|
| C2 | the judge reviews the method; after a NOT OK the coder gets the reason and rewrites the method once |
| C3 | as C2, and the judge also reads its earlier reviews of the same class, its memory |
| Control | as C2, but after a NOT OK the coder learns the verdict without the reason |

There is no setup without the judge. The baseline is inside each setup: the first version of
each method, written before any feedback, against the final one. The control separates the
effect of the judge's reason from that of a second attempt.

All three ran three times with each of two limits of output tokens for the coder, 4000 and 8000
per method. A first run with 4000 tokens came before the repetitions and is reported apart.

**One method in C2.** (1) The coder writes the method. (2) The judge gets the skeleton with the
docstrings, the methods written so far and the new one, never the tests, and it runs no code.
(3) It answers OK or NOT OK with a reason. (4) After a NOT OK the
coder gets the reason in the same conversation and rewrites the method once. (5) The final version
joins the methods already written, and the next method starts. When the class is finished, the
harness runs all its tests on the first and on the final versions: that is the grade.

**Built**

- **Class selection.** 71 of the 100 ClassEval classes (289 methods): we drop the classes that
  benchmarks+ marks as problematic, plus two with trivial or broken methods. 10 are development
  classes for the pilot; the analysis uses the other 61. Methods follow the skeleton, except that a
  called method comes before its caller.
- **Prompt.** The class skeleton with all the docstrings, the methods written so far and the name
  of the next method.
- **Coder.** `qwen/qwen3.5-9b` on OpenRouter, with low reasoning effort. It writes one method at
  a time and rewrites it after a NOT OK, without ever seeing the tests or running code. Its limit
  is 8000 output tokens per request; the first run had 4000, and the instructors agreed to double
  it. `--max-tokens 4000` gives the lower limit back. The pilot also tried `qwen3.8-27b`, which
  already passes 82% of the methods.
- **Judge.** `gpt-6-luna` on OpenAI, with medium effort. It answers OK or NOT OK with a reason, and
  the reason is the feedback. The judge of the study is v1: it reads the docstrings and the code,
  runs nothing and never sees the tests. The pilot also tried judges that run code of their own
  (v2 to v5) and two variants of v1 (v6, v7). They agreed with the tests about as often as v1
  (kappa 0.47 to 0.54, v1 0.52), and two passes of v1 already differ on 7 of 71 verdicts, more
  than any variant gains. Two options are built and not used in the full runs: the judge can say
  how sure it is, from 0 to 100 (`--confidence`), and look at the method again when it is unsure
  (`--min-confidence`). On the pilot the confidence was 95 or more for 68 of 71 verdicts, right or
  wrong.
- **Control.** With `--no-reason` the coder learns after a NOT OK that the method was rejected,
  without the judge's reason. Through `--reuse` it starts from the first versions and reviews of
  its C2 run, so the two runs differ only in that message.
- **Judge memory (C3).** From the second method of a class, the judge's message lists its earlier
  reviews of that class: verdict, reason, and whether the method was then rewritten. It is the
  memory module of the paper, which stores past judgments and no ground truth.
- **Test harness.** Each ClassEval test class runs in its own process. A missing method becomes a
  stub, so it fails only its own tests. 4 methods pass even as stubs; we report results with and
  without them.
- **Judge vs tests.** After a run, the judge's verdict on each first version is set next to the
  grade of the same version. It gives TPR, TNR and Cohen's kappa, and the list of disagreements.
  We label a part of them by hand: two raters work apart, then settle a consensus
  (`label_sheet.py`). None of this is part of the loop.
- **Analysis.** McNemar tests paired by method and bootstrap intervals over classes.

**Where we are** (7 December)

- C2, C3 and the control have run on the 61 test classes three times with 4000 tokens and three
  times with 8000, after a first run with 4000 tokens. The
  [midway report](docs/Neural%20Code%20Analysis%20-%20Midway%20Reporting%20-%20Panzarella%20Buser.pdf)
  describes the state of 21 November. The repetitions with 4000 tokens came later and lowered the
  gain it reports.
- Our labels of the methods on which judge and tests disagree are done: 28 methods of the pilot
  and 20 of a C2 run (4 and 5 December).
- The analysis is closed. On 6 December we ran again every command listed in
  [Results](#6-results) and the numbers are the same. For the 4000 tokens the three repetitions
  are the result, and the first run is reported apart.
- The [final report](docs/Neural%20Code%20Analysis%20-%20Final%20Project%20Report%20-%20Panzarella%20Buser.pdf)
  is written (7 December). The presentation of 17 December comes next; the dates are in the
  [roadmap](docs/roadmap_midway.md).

## 3. Quick start

Python 3.13, plus the OpenAI and OpenRouter keys from the course.

```bash
git clone https://github.com/DominikPanzarella/agent-as-a-judge.git
cd agent-as-a-judge
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env          # then write the two keys in .env (git ignores it)
./scripts/download_data.sh    # ClassEval and benchmarks+ -> data/raw/
```

## 4. Usage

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

`analyze.py` reports pass rates before and after the feedback, the judge's TPR and TNR, what a
rewrite does after a NOT OK, McNemar tests and bootstrap intervals between runs; `--sample 20`
draws disagreements for the error analysis. `label_sheet.py` writes the cases and the two raters'
sheets in `runs/labels/`; `--merge` gives the agreement between the raters and `--score` sets the
consensus against the tests and the judges.

## 5. Project layout

```
docs/          diagrams, charts (figures/) and the roadmap
scripts/
  download_data.sh, select_classes.py, order_methods.py, pick_dev_classes.py   data
  harness.py, check_docstring_examples.py, check_field_order.py               checks
  coder.py, judge.py, loop.py, budget.py, check_api.py                         runs
  pilot_report.py, pilot_controls.py, check_claims.py, compare_judges.py,
  label_sheet.py, plot_results.py, analyze.py                                  results
data/selection/  the kept classes, method order, development classes, weak tests
runs/            one folder per run with a JSON file per class, plus cost_log.csv
runs/labels/     our labels: the cases, the two raters' sheets and the consensus
```

Each JSON file in `runs/` holds, per method, the code, the judge's review and revision when there
is one, the token counts, the cost and the test result.

## 6. Results

All runs are on the 61 test classes (251 methods), with coder `qwen3.5-9b` and judge v1. The
chart shows every run: how many methods pass their tests before the feedback and after it.

![Methods passing before and after the feedback, with 4000 and with 8000 tokens](docs/figures/full_runs_compared.png)

**With 4000 output tokens, three repetitions** (4 December). Methods passing before and after
the feedback, of 251 per run:

| | C2 | C3 | Control |
|---|---|---|---|
| Repetition 1 | 168 → 180 | 173 → 184 | 174 → 186 |
| Repetition 2 | 175 → 180 | 173 → 174 | 165 → 166 |
| Repetition 3 | 184 → 189 | 183 → 187 | 194 → 190 |
| Together, of 753 | 527 → 549 | 529 → 545 | 533 → 542 |
| Gain in points, with 95% interval | +2.9 [+0.4, +5.6] | +2.1 [0.0, +4.5] | +1.2 [-0.6, +2.9] |
| Methods fixed, broken | 41, 19 | 32, 16 | 27, 18 |
| NOT OK and rewrites | 239 | 233 | 245 |
| Cost of the three runs | 0.38 $ | 0.25 $ | 0.19 $ |

A first run with 4000 tokens came before the repetitions: C2 and C3 on 12 November, the control
on 19 November, on another provider of the same model. C2 went from 165 to 186 methods (+8.4
points [+4.4, +12.9]), C3 from 169 to 182 (+5.2 [+1.7, +9.4]) and the control from 164 to 165
(+0.4 [-1.6, +2.5]). It is the row named first run in the chart, and the totals above leave it out.

**With 8000 output tokens, three repetitions** (16 and 17 November).

| | C2 | C3 | Control |
|---|---|---|---|
| Repetition 1 | 190 → 197 | 190 → 193 | 190 → 189 |
| Repetition 2 | 191 → 190 | 192 → 192 | 192 → 197 |
| Repetition 3 | 190 → 196 | 190 → 194 | 186 → 188 |
| Together, of 753 | 571 → 583 | 572 → 579 | 568 → 574 |
| Gain in points, with 95% interval | +1.6 [-1.4, +4.5] | +0.9 [-1.7, +3.5] | +0.8 [-1.1, +2.6] |
| Methods fixed, broken | 34, 22 | 29, 22 | 24, 18 |
| NOT OK and rewrites | 232 | 241 | 243 |
| Cost of the three runs | 0.36 $ | 0.34 $ | 0.26 $ |

![The gain after the feedback, with 4000 and with 8000 tokens](docs/figures/full_differences.png)

- **RQ1, does the feedback improve the code?** With 4000 tokens it does, by a little. Over the
  three repetitions C2 gains 2.9 points [+0.4, +5.6], McNemar p = 0.006. The first run had shown
  8.4 points and turned out to be the most favourable of the four. With 8000 tokens about 190
  methods already pass before any feedback, and the gain of C2 is 1.6 points, with an interval
  that includes zero.
- **Does that gain come from the judge's reason?** The evidence is weak. With 4000 tokens the
  control gains 1.2 points [-0.6, +2.9] and ends 0.9 points below C2 [-4.0, +2.2]; with 8000 it
  ends 1.2 points below [-3.0, +0.8]. On the failing methods that the same review rejects in
  both, the coder fixes 13 of 50 with the reason and 6 without it under the lower limit, 10 and
  9 of 49 under the higher one.
- **RQ2, does the judge's memory help?** It does not, under either limit. C3 against C2 is -0.5
  points [-3.1, +2.0] with 4000 tokens and -0.5 [-2.0, +1.0] with 8000. On the same code the
  memory changes 20 of 345 verdicts in the first case and 30 of 359 in the second, about as often
  as two passes of the same judge differ on the pilot (7 of 71).
- **RQ3, how often is the judge wrong?** Against the tests it accepts about three in four of the
  methods that pass and rejects about six in ten of those that fail. Its kappa is 0.33 with 4000
  tokens and 0.31 with 8000, against 0.52 on the pilot classes. More than half of its rejections
  hit methods that already pass (55% and 58%). The tests are not always right in those cases:
  by [our labels](#the-judge-against-our-labels) the judge is right on 22 of 35 disagreements
  and the tests on 9.

![The judge against the tests](docs/figures/full_judge.png)

Read together, the two limits say that the feedback helps a little when the first versions are
weaker and stops helping once they are good. The limit itself matters more: 8000 tokens without
any feedback give about 190 methods, and 4000 tokens with the feedback give 183 on average.

### Comparing the setups

The table puts the six conditions side by side. For each it gives the share of the 753 methods
that pass before and after the feedback, the methods the judge rejects, those that go from
failing to passing (fixed) and those that go from passing to failing (broken). The three
repetitions are added up.

| | Pass before | Pass after | Rejected | Fixed | Broken |
|---|---|---|---|---|---|
| 4000 tokens, C2 | 70.0% | 72.9% | 239 | 41 | 19 |
| 4000 tokens, C3 | 70.3% | 72.4% | 233 | 32 | 16 |
| 4000 tokens, control | 70.8% | 72.0% | 245 | 27 | 18 |
| 8000 tokens, C2 | 75.8% | 77.4% | 232 | 34 | 22 |
| 8000 tokens, C3 | 76.0% | 76.9% | 241 | 29 | 22 |
| 8000 tokens, control | 75.4% | 76.2% | 243 | 24 | 18 |

![After a NOT OK: methods fixed and methods broken by the rewrite](docs/figures/full_after_rejection.png)

The chart counts the rejected methods alone. In the table, fixed and broken also include a few
methods whose result changes because another method of their class was rewritten.

- C3 and C2 end level under both limits. In the single repetitions the sign of their difference
  changes.
- The judge's reason fixes more failing methods than the bare verdict: 36% of the rejected ones
  against 21% with 4000 tokens, 31% against 24% with 8000. Passing methods break about as often
  with the reason as without it, so the final counts stay close.
- A wrong rejection has a cost under both limits. The rewrite breaks 14 of 132 passing methods
  with 4000 tokens and 21 of 134 with 8000, and more than half of the judge's rejections fall on
  passing methods.
- With 4000 tokens the coder changes a lot from one run to the next. The same command gives
  between 165 and 184 passing first versions of 251. Across the three repetitions of C2, 128
  methods pass at the first attempt every time, 35 never do and 88 change; with 8000 tokens they
  are 163, 36 and 52. One run under the lower limit says little, which is how the first run
  misled us.
- 23 methods pass in none of the nine runs with 4000 tokens and 25 in none of the nine with
  8000, before or after the feedback.

Three things limit these results. The coder is unstable with 4000 tokens, so even three
repetitions leave wide intervals. A control takes about 170 of its 251 first versions from its
C2; the others are written again because an earlier method of the class was rewritten
differently. The cleanest comparison is the one on the methods that the same review rejects in
both. With 4000 tokens, 16 to 23 of the 251 first replies of C2 had no usable method because
the coder spent the limit on reasoning; they get no review and count as failing. With 8000
tokens they are 4 or 5 per run.

The numbers come from `analyze.py --classes test --pool C2-9b-4k C3-9b-4k C2n-9b-4k`, the same
command with `8k`, and `analyze.py --classes test C2-9b C3-9b C2n-9b` for the first run. All the
runs so far cost 2.66 $ of the 20 $ available.

### The judge against our labels

Some ClassEval tests ask for behaviour the docstring never mentions, so a disagreement between
the judge and the tests does not say who is wrong. The two of us labelled the methods by hand.
Each read the docstring, the code and the tests, and wrote correct, wrong or unclear before
opening the judge's verdict. The criterion was written before reading any case: a method is
correct if it does what its docstring and the rest of the class ask, on the inputs the docstring
describes. We then settled together the methods on which we differed.

There are two sets. The first has 28 methods of the pilot: the 18 on which any judge of the pilot
disagrees with the tests, and 10 drawn among those on which v1 agrees with them. The second has
20 of the 66 disagreements of the first C2 repetition with 4000 tokens, drawn at random. We gave
the same label to 19 of the 28 pilot methods (Cohen's kappa 0.42) and to 18 of the 20 of C2
(kappa 0.76).

| Judge v1 against the tests | Methods | Judge right | Tests right | Unclear |
|---|---|---|---|---|
| Pilot: judge says OK, tests fail | 6 | 5 | 1 | 0 |
| Pilot: judge says NOT OK, tests pass | 9 | 4 | 2 | 3 |
| C2: judge says OK, tests fail | 11 | 9 | 2 | 0 |
| C2: judge says NOT OK, tests pass | 9 | 4 | 4 | 1 |
| Together | 35 | 22 | 9 | 4 |

![When the judge and the tests disagree, who is right?](docs/figures/labels_who_is_right.png)

- When the judge accepts a method that fails its tests, the judge is right on 14 of 17. In 12
  of them a test asks for something the docstring does not say, such as merging a stock that is
  already in the portfolio. In the other 2 the test fails inside another method of the class.
- When the judge rejects a method that passes its tests, it is right on 8 of 18: these are bugs
  that no test checks. In 2 of them (P19, P22) the verdict is right but the reason is not, since
  the judge asks to reduce the stock and the bug is the return value. On 6 it rejects a correct
  method, 5 times by asking for something the docstring does not ask for. The last 4 are unclear
  because the docstring can be read both ways.
- The kappa against the tests therefore understates the judge. Its rejections remain the weak
  side, since they are what sends a passing method back to the coder.
- On the 10 pilot methods drawn among the agreements, our labels confirm both the judge and the
  tests.
- On the 24 pilot methods with a clear label the tests are right on 13, v1 on 19, and the pilot
  judges that can run code (v2 to v5) on 19 to 21. Two of v1's points are P19 and P22, which it
  rejects for the wrong reason. These methods were chosen because a judge and the tests disagree
  on them, so the counts say nothing about all the methods.

The samples are small, and the C2 sample comes from one repetition. Both raters saw the result of
the tests before labelling. The labels, the two raters' sheets and the notes on each decision are
in `runs/labels/`; the numbers come from `label_sheet.py --score` and
`label_sheet.py --run C2-9b-4k-r1 --score`.

## 7. References and data

- Zhuge et al., "Agent-as-a-Judge: Evaluate Agents with Agents", ICML 2025.
  https://arxiv.org/abs/2410.10934
- Du et al., "ClassEval: A Manually-Crafted Benchmark for Evaluating LLMs on Class-level Code
  Generation", 2023. https://arxiv.org/abs/2308.01861 (data: CC BY-NC 4.0)
- benchmarks+, from "Examining Benchmark Quality in Code Generation".
  https://doi.org/10.5281/zenodo.21031875 (data: CC BY 4.0)

The data sets are not stored here; `scripts/download_data.sh` fetches them.

Course: Neural Code Analysis, USI, Prof. Gabriele Bavota, with Alessandro Giagnorio as teaching
assistant. The course provided the OpenAI project and the OpenRouter key.
