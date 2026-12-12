# Roadmap to the midway report (19 November 2026) and beyond

The midway report is at most 2 pages, uploaded on iCorsi by midnight of 19 November. It needs the
title, the team, the changes to the plan, the status with numbers, and a schedule until
16 December. Tick a box by changing `[ ]` into `[x]`.

![Architecture](architecture_base.png)

The judge's memory, with the dashed border, is only in C3. The source is `architecture.tex`.

## Course dates

- 12 and 16 November: labs.
- 19 November: midway report, by midnight.
- 23 or 26 November: 1-to-1 meetings, if the instructors call us.
- 14 December: last lab.
- 16 December: final report, at most 10 pages plus 2 for references.
- 17 December: 5-minute presentation.

## Done

- [x] **Data and classes.** 71 of the 100 ClassEval classes, 289 methods (`select_classes.py`).
- [x] **Method order** (`order_methods.py`). Checked against the fields too: no change needed.
- [x] **Test harness** (5 Nov). References pass all 289 methods; 4 methods pass even as stubs.
- [x] **APIs** (6 Nov). Coder qwen3.8-27b in bf16 (qwen3.6-27b has no full-precision provider),
  judge GPT-6 Luna.
- [x] **Coder, setup C0** (6 Nov). One method per request, never seeing the tests.
- [x] **Judge v1 and v2** (6 Nov). v1 reads the code; v2 can also run it, up to 5 times.
- [x] **Pilot with the 27B** (7 Nov, 10 development classes, 38 methods). Against the tests the
  judge looks close to chance (kappa at most 0.21). Against our labels of the 15 disputed methods
  it reaches 0.60, because the tests often check things the docstring does not say. With medium
  effort all the judge's concrete claims were true, so we keep the judge with medium effort.
- [x] **Setup C2 on the development classes** (7 Nov, 27B and judge v2). 3 methods fixed, 2
  broken. It starts from worse first versions than C0, so the coder's randomness hides the effect
  of the feedback.
- [x] **Checks after the literature review** (8 Nov, `pilot_controls.py`). Rewriting the rejected
  methods without feedback does about as well as C2's revisions. The judge catches 15 of 22 failing
  methods of the 9B and 5 of 19 of the 27B, whose failures are mostly hidden requirements.
  Charts of the pilot: `figures/judge_kappa.png`, `judge_claims.png`, `disagreements.png`,
  `setups_first_final.png`, `judge_rates.png`; of the judge's prompts: `judge_variants.png`.

## Week 2 (9 to 15 November)

- [x] **The judge on the pilot classes** (11 Nov), the instructors' first step. The 9B's
  methods of the 10 pilot classes are already written and graded (runs `C0-9b`, `C0-9b-r2`); we
  measure judge v2 on them (TPR, TNR, kappa) and try prompt variants, without the tests
  (`judge.py --version v3`, `v4`, `v5`; `compare_judges.py`). v3 judges only what the docstring
  asks, v4 fails only serious problems (after CodeJudge, Tong and Zhang 2024), v5 tries every
  behaviour the docstring names; v1 stays as the fallback if the judge may not run code. Rule
  fixed before the runs: a variant replaces v2 only if it gets more methods right than v2 by more
  than v2 differs from its own repeat, and the gain does not come from requirements found only in
  the tests (we read the changed verdicts). Otherwise v2 stays.
  Round 1 (11 Nov, 0.11 $): kappa 0.50 to 0.54 for every prompt; no variant changes more than 5
  of 71 verdicts, and the repeat of v2 changes 1. No variant replaces v2, and v1 is almost as
  good without running code (kappa 0.52 against 0.54): on 12 November **v1 became the judge of
  the study**. 11 of the 18 methods with a disagreement are wrong for every judge: mostly
  docstring and tests saying different things. The labels by hand (`label_sheet.py`) come after
  the midway.
- [x] **C3 and the judge's confidence, built** (12 Nov, no request sent). C3 is C2 where the
  judge also reads its earlier reviews of the same class. The judge can add a confidence from 0
  to 100 to its verdict, and below a threshold look at the method again, at most twice.
- [x] **The confidence on the pilot classes** (12 Nov, 0.02 $). Rules fixed
  before the run. The field stays in the full runs only if v2 with it gets no more than one
  method fewer right than v2, the difference between v2 and its repeat, and if the verdict the
  tests confirm has the higher confidence in at least 65% of the pairs (50% is chance). The
  second look is then tried with a threshold taken from the pilot's confidences, under the rule
  of the prompt variants. If a rule fails, the full runs use v2 as it is.
  Result: the field does not move the verdicts (1 of 71 changes, as in the repeat of v2), but
  the confidence says little. It goes from 82 to 100, 68 of 71 verdicts have 95 or more, and 11
  of the 15 verdicts the tests contradict have 99 or 100; the confirmed verdict has the higher
  one in 64% of the pairs. The second rule fails: **the full runs do not use the
  confidence**, and the second look is not tried, since any threshold would send back 3 methods
  at most.
- [x] **Prompt variants of the judge that only reads** (12 Nov, 0.05 $). The variants of
  11 November were tried on v2, which runs code; v1 has one prompt so far. v6 is v1 with the
  paragraph of v3 (judge only what the docstring asks) and v7 is v1 with the paragraph of v4
  (fail only serious problems); neither needs to run code. Rule fixed before the runs, the one of
  11 November: a variant replaces v1 only if the methods it gets right and v1 gets wrong, minus
  the opposite ones, are more than the verdicts that change between v1 and its own repeat, and
  the gain does not come from requirements found only in the tests (we read the changed
  verdicts). If both pass, the one with more methods right. Otherwise v1 stays.
  Result: the repeat of v1 changes 7 of 71 verdicts. v6 gets 2 methods right that v1 gets wrong
  and 3 the other way; v7 gets 5 and 4. Neither gain is more than 7, so **v1 stays**. Kappa
  goes from 0.47 (v6) to 0.59 (the repeat of v1). v1 changes more between two passes than v2
  did (1 of 71): about one verdict in ten of the judge is noise.
- [x] **One full run of C2** (12 Nov, 0.18 $) on the 61 test classes (`loop.py --classes test`),
  with the 9B and judge v1; then we tell the instructors the budget spent.
  Result: 165 of 251 methods pass in the first versions and 186 in the final ones, +8.4 points
  [+4.4, +12.9]; 75 revisions fix 22 methods and break 1. Judge against the tests: kappa 0.30,
  TPR 0.76, TNR 0.55. 21 first replies have no usable method.
- [x] **One full run of C3** (12 Nov, 0.09 $) on the same classes, taking from C2 every first
  version and review whose input is the same (`loop.py --reuse`): between two runs of the 9B,
  18% of the pilot methods change result, more than any effect we expect from the memory.
  Result: 173 of 251 first versions and 61 reviews come from C2. 169 methods pass in the first
  versions and 182 in the final ones, +5.2 points [+1.7, +9.4]. Against C2: -1.6 points
  [-4.7, +1.5], McNemar p = 0.42. On the same code the memory changes 10 of 95 verdicts, as
  many as two passes of v1 differ on the pilot (7 of 71): no effect of the memory is visible.
- [x] **Analysis** (12 Nov). Pass rates before and after the feedback in C2, C3 against C2
  on the same methods, with and without the weak methods, McNemar tests and bootstrap intervals;
  the judge's TPR and TNR come from the same files (`analyze.py`). The charts of the full runs
  now cover both token limits: `figures/full_runs_compared.png`, `full_differences.png`,
  `full_judge.png` (`plot_results.py`).

## 16 to 19 November: midway report

- [x] **Draft** (13 Nov), to bring to the lab of 16 November.
- [x] **Submission** (19 Nov).

## After the midway (20 November to 17 December)

- [x] **Judge vs tests by hand** (20 to 26 Nov; done 4 and 5 Dec). Our labels of 28 pilot methods
  (`label_sheet.py`, two raters, then consensus) and the error analysis of 20 disagreements of C2
  (`analyze.py --sample 20`).
  - [x] The 28 pilot methods (4 Dec). The two raters agree on 19 of 28 (kappa 0.42); the consensus
    has 15 correct, 9 wrong, 4 unclear. v1 and the tests disagree on 15 methods: v1 is right on 9,
    the tests on 3, 3 are unclear (`label_sheet.py --score`). The tests fail 5 correct methods for
    something the docstring never asks.
  - [x] 20 disagreements of `C2-9b-4k-r1`, same criterion and same sheet (5 Dec;
    `label_sheet.py --run C2-9b-4k-r1`). The two raters agree on 18 of 20 (kappa 0.76); the
    consensus has 13 correct, 6 wrong, 1 unclear. v1 is right on 13 of the 20, the tests on 6. When
    v1 accepts a method the tests fail, it is right on 9 of 11. When it rejects one the tests pass,
    it is right on 4 of 9.
- [x] **Control and repetitions with 8000 tokens** (16 and 17 Nov, 0.96 $), approved by the
  instructors. C2, C3 and the control without the judge's reason, three times each on the 61
  classes (`loop.py --no-reason`, `--max-tokens`; `analyze.py --pool`). Together: C2 from 571 to
  583 methods of 753, +1.6 points [-1.4, +4.5]; C3 +0.9 [-1.7, +3.5]; control +0.8 [-1.1, +2.6].
  Control against C2: -1.2 [-3.0, +0.8]; C3 against C2: -0.5 [-2.0, +1.0]. With good first
  versions the feedback, the reason and the memory give no gain that we can tell from zero.
- [x] **The six conditions side by side** (21 Nov, no request sent). One table for C2, C3 and the
  control under both limits, and what a rewrite does after a NOT OK
  (`figures/full_after_rejection.png`, `analyze.py`). C3 never does better than C2, and the
  judge's reason fixes half of the rejected failing methods with 4000 tokens against 4 of 42
  without it. The copy of the midway report in `docs/` has the table too.
- [x] **Three repetitions with 4000 tokens** (4 Dec, 0.83 $). C2, C3 and the control, because
  the gain of 8.4 points with that limit came from one run. Together: C2 from 527 to 549 methods
  of 753, +2.9 points [+0.4, +5.6]; C3 +2.1 [0.0, +4.5]; control +1.2 [-0.6, +2.9]. Control
  against C2: -0.9 [-4.0, +2.2]; C3 against C2: -0.5 [-3.1, +2.0]. The first run was the most
  favourable of the four. On the failing methods that the same review rejects in both, the
  coder fixes 13 of 50 with the reason and 6 without it.
- [ ] **One or two variants of the judge** (30 Nov to 6 Dec), the ones the instructors accept: a
  judge that writes its own tests from the docstring and runs them, never ClassEval's, and more
  than one rewrite per method, compared with C2 at the same number of attempts.
- [ ] **C3 as a flywheel**, if time and budget allow. Rounds of classes; between rounds the judge
  keeps a memory of its mistakes, confirmed by hand. Today's C3 has no rounds and no such check.
- [x] **Full analysis** (6 Dec), answering RQ1, RQ2 and RQ3. Every command of the README's
  results ran again and gave the same numbers. With 4000 tokens the three repetitions are the
  result and the first run is reported apart. The answers are in the README.
- [x] **Charts and diagram redrawn** (7 Dec) with the rules of the Visual Analytics course: bars
  from zero, one bar per part and no stacks, grey with one stronger colour, red for 4000 tokens
  and grey for 8000 in every chart of the full runs. The 95% intervals are now in
  `figures/full_differences.png`; `figures/full_runs_compared.png` shows the two counts of each
  run.
- [x] **One palette and a shorter README** (8 Dec). Every chart uses red, grey and pale grey.
  The README keeps the results, the setup and the commands; the rest is in the final report.
- [x] **Final report** (7 Dec), in the ACM sigplan template, 6 pages:
  `Neural Code Analysis - Final Project Report - Panzarella Buser.pdf`. Due on 16 December.
- [ ] **Presentation** (17 Dec).

## Feedback at the lesson of 19 November

- [x] **The control for the run with 4000 tokens** (19 Nov, 0.08 $). Run `C2n-9b`, on the first
  versions and reviews of `C2-9b`: from 164 to 165 methods, +0.4 points [-1.6, +2.5]. Against
  C2: -8.4 [-13.5, -3.7], McNemar p < 0.001. With that limit the judge's reason carries the gain.
- [x] **The run with 4000 tokens is a result**, shown apart from the runs with 8000 tokens.
- [x] **Clearer charts, with intervals**: methods passing before and after the feedback in every
  run, with the 95% interval of the count after, one panel per limit
  (`figures/full_runs_compared.png`), and the gain of each setup with its interval
  (`figures/full_differences.png`).

## Decisions after the first full run (the instructors' answer to our mail)

- [x] **Three repetitions** of C2 and C3.
- [x] **The control without the judge's reason** on the 61 classes: the rejected methods are
  rewritten without the reason, to separate the feedback from the second attempt.
- [x] **C3 can stay as it is.** More advice comes after the midway report, without changing
  what is planned.
- [x] **The coder's limit doubles** from 4000 to 8000 output tokens, and no further.
- [x] **The judge's reviews stay on file**, to quote as examples in the final report. Every run
  file in `runs/` already holds the verdict and the reason of each review.

## Decisions of 12 November (the simplest version for the midway)

- [x] **The judge of the study is v1**: it reads the docstrings and the code and runs nothing. On
  the pilot it agrees with the tests about as often as the judges that run code (kappa 0.52
  against 0.54).
- [x] **Only C2 and C3 before the midway.** The checks by hand of judge against tests, and a
  judge that writes tests of its own, come after.
- [x] **C3: the memory is the judge's earlier reviews of the same class**, as in the paper's
  memory module. No rounds and no checks by hand, and nothing from the tests reaches the judge.
- [x] **The judge's confidence**, built as an option: one more field of its answer, and an unsure
  judge looks again. On the pilot it said little, so the full runs do not use it. The coder still
  rewrites a method at most once, so the budget of C2 does not change.

## Decisions of 11 November (the instructors' answer)

- [x] **C1 is dropped**: the study is about feedback given step by step. C2 first, C3 if time and
  budget allow; the budget of C1 goes to more prompt trials for the judge. Its code and its pilot
  runs were removed on 12 November.
- [x] **The judge never sees the tests.** It works only with what exists when the code is written:
  the docstring and the code so far. The tests only give the grade.
- [x] **The coder never sees the tests and runs no code.** Its memory is the judge's verdict in the
  prompt of the second attempt, which C2 already does.
- [x] **Coder: `qwen/qwen3.5-9b`**, which leaves more room for the feedback.
- [x] **One full run first**, then a report of the budget, then a decision on repetitions.
- [x] **Always a coder and a judge** (10 Nov). C0 and C4 are dropped. The baseline is the first
  version of each method, written before any feedback, against the final one.

## Later variants, to discuss with the instructors

Each comes with its reason and source.

- [x] **Same first versions in every setup** (12 Nov, `loop.py --reuse`). C3 takes from C2 every
  first version whose input is the same, 173 of 251, since two identical runs of the pilot differ
  by 3 methods, as much as the feedback.
- [ ] **Our labels next to the tests, with TPR and TNR.** The paper judges its judge against human
  experts, and our tests and docstrings often disagree. We write the labelling criteria first,
  because people change them while labelling (Shankar et al. 2024, "criteria drift").
- [ ] **Feedback with evidence**, only with a judge that runs code, which v1 does not. The coder
  also gets the code the judge ran and its output. Grounded critiques work better (CRITIC, Gou et
  al. 2024), and in the pilot the claims of judge v2 with medium effort were all true.
- [ ] **A judge that checks one docstring requirement at a time**, like the paper's ask module,
  with a third verdict, NOT SPECIFIED, that never reaches the coder. Both methods broken in the
  pilot of C2 were correct code rejected for behaviour the docstring does not describe. Telling an
  underspecified task apart from a wrong solution works better as a separate step (Edwards and
  Schuster 2026). It also writes its checks from the docstring before reading the code, because
  tests written by a model carry a bias that can mislead the feedback (Chen et al., ACL 2025).
- [x] **C3 without a manual check** (12 Nov): today's C3. The memory holds the judge's reviews as
  they are, as in the paper's memory module, and nothing from the tests.
- [ ] **A careful memory in C3**, the flywheel above: only corrections we confirm by hand, at most
  about ten. The paper found its memory module harmful, because errors spread to later verdicts.
  Against today's C3, it shows how much the check matters.
- [ ] **The flywheel with a third model as reviewer.** A model of a third family, neither Qwen nor
  GPT, reads each disagreement (docstring, tests, code, the judge's reason) and decides in our
  place who is right. On the development classes we first compare it with our labels. Models tend
  to favour their own outputs (Panickssery et al. 2024); a model that judges a judge is the
  meta-judge of Wu et al. 2024, and a panel of different models is the jury of Verga et al. 2024.
- [ ] **Two controls**: empty feedback (NOT OK without the reason) and resampling (the method
  written again without feedback). They separate the effect of the reason from that of a second
  attempt; in a placebo-controlled study resampling did as well as feedback (Iscan 2026).
- [ ] **Count the revisions that change behaviour.** The coder must always rewrite, so it also
  follows wrong reviews (sycophancy, Sharma et al. 2024).
- [ ] **The judge as an evaluator.** TPR and TNR from the development classes correct the judge's
  pass rate on the other 61 classes (Rogan and Gladen formula).
- [ ] **pass^k if we repeat runs**: the share of methods that pass in all k runs (from τ-bench).

Sources: Zhuge et al. 2025 (the paper); Panickssery et al. 2024 (arXiv 2404.13076); Wu et al. 2024
(Meta-Rewarding, arXiv 2407.19594); Verga et al. 2024 (juries, arXiv 2404.18796); Shinn et al. 2023
(Reflexion, arXiv 2303.11366); Chen, Lin et al. 2024 (Self-Debug, arXiv 2304.05128); Edwards and
Schuster 2026 (arXiv 2603.26233); Chen et al. 2025 (ACL, 2025.acl-long.881); Iscan 2026 (arXiv
2606.31511); Gao et al. 2023 (ICML); Pan et al. 2024 (arXiv 2402.06627); Sharma et al. 2024 (arXiv
2310.13548); phase 14 (lessons 03 and 05), 16.23 and 18.02 of AI Engineering from Scratch
(https://github.com/DominikPanzarella/ai-engineering-from-scratch); lectures 4, 5, 6 and 14 of
Engineering AI Systems, USI
(https://www.composablesystems.org/courses/engineering-ai-systems/fa2026/).

## Open decisions

- [x] **Coder** (11 Nov): qwen3.5-9b. In the pilot it passed 61 to 68% of the methods (the 27B
  82%), and the judge caught 15 of its 22 failures.
- [x] **Repetitions** (11 Nov): one full run, then we decide with the instructors, who chose
  three. A simulation on the 251 test methods: an effect like the pilot's is detected 16% of the
  time with one run, about 48% with three.
- [x] **Same budget across setups**: one revision per method in C2.
- [x] **The lab note "classes with the 1st methods implemented"** meant the method order, already
  done.
- [x] **Coder memory and tests for the coder** (11 Nov): neither; see the decisions above.
- [x] **Can the judge run code of its own (`run_python`)?** (12 Nov) No: the study uses judge v1.
- [x] **Judge effort** (7 Nov). Medium: its claims were all true.
