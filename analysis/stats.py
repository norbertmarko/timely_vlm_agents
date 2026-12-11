"""Intervals and tests. Episodes are the unit of generalisation: repeats and models are nested in
episodes, so differences are bootstrapped by resampling episodes."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm


def wilson(successes: int, n: int, level: float = 0.95) -> tuple[float, float]:
    if n == 0:
        return (np.nan, np.nan)
    z = norm.ppf(0.5 + level / 2)
    p = successes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def cluster_bootstrap_mean(
    df: pd.DataFrame, value: str, cluster: str, resamples: int, seed: int, level: float = 0.95
) -> tuple[float, float]:
    """CI of the run-level mean, resampling clusters (episodes) with replacement."""
    groups = df.groupby(cluster)[value].agg(["sum", "count"])
    if len(groups) < 2:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    picks = rng.integers(0, len(groups), size=(resamples, len(groups)))
    sums, counts = groups["sum"].to_numpy(float)[picks].sum(1), groups["count"].to_numpy(float)[picks].sum(1)
    means = sums / counts
    tail = (1 - level) / 2
    return tuple(np.quantile(means, [tail, 1 - tail]))


def paired_difference(
    df: pd.DataFrame, value: str, group: str, a: str, b: str, cluster: str, resamples: int, seed: int
) -> dict:
    """Mean of `value` for group a minus group b, paired by cluster: CI and a two-sided bootstrap
    p-value (share of resamples on the other side of zero, doubled)."""
    per = df[df[group].isin([a, b])].groupby([cluster, group])[value].mean().unstack(group)
    per = per.dropna()
    if per.empty or a not in per or b not in per:
        return {"diff": np.nan, "low": np.nan, "high": np.nan, "p": np.nan, "episodes": 0}
    diffs = (per[a] - per[b]).to_numpy()
    rng = np.random.default_rng(seed)
    boot = diffs[rng.integers(0, len(diffs), size=(resamples, len(diffs)))].mean(1)
    low, high = np.quantile(boot, [0.025, 0.975])
    p = min(1.0, 2 * min((boot <= 0).mean(), (boot >= 0).mean()))
    return {"diff": diffs.mean(), "low": low, "high": high, "p": p, "episodes": len(diffs)}


def holm(pvalues: list[float]) -> list[float]:
    order = np.argsort(pvalues)
    adjusted = np.empty(len(pvalues))
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, (len(pvalues) - rank) * pvalues[index])
        adjusted[index] = min(1.0, running)
    return adjusted.tolist()
