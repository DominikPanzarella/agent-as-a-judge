"""The statistics the analysis scripts share: intervals, tests and agreement measures."""
import math


def wilson(k, n, z=1.96):
    """Wilson interval of the share k / n, 95% by default; (nan, nan) when n is 0."""
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


def cohen_kappa(a, b):
    """Cohen's kappa of two raters who label the same cases, with any set of labels."""
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    chance = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return (observed - chance) / (1 - chance) if chance < 1 else float("nan")
