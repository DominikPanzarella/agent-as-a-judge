"""The statistics the analysis scripts share: intervals, tests and agreement measures."""
import math

from scipy.stats import binomtest


def wilson(k, n, z=1.96):
    """Wilson interval of the share k / n, 95% by default; (nan, nan) when n is 0."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def mcnemar_p(only_a, only_b):
    """Exact McNemar test: p-value of the pairs that change one way (only_a) against the other (only_b).

    It is a two-sided binomial test on the discordant pairs; with none, the p-value is 1.
    """
    return binomtest(min(only_a, only_b), only_a + only_b).pvalue if only_a + only_b else 1.0


def cohen_kappa(a, b):
    """Cohen's kappa of two raters who label the same cases, with any set of labels."""
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    chance = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return (observed - chance) / (1 - chance) if chance < 1 else float("nan")
