"""Exact inference for a piecewise-constant Poisson process on an annual grid."""
from dataclasses import dataclass
from math import comb, log
import numpy as np
from scipy.special import gammaln, logsumexp
from scipy.stats import betaprime, gamma


@dataclass
class Fit:
    y: np.ndarray
    shape: float
    rate: float
    minimum: int
    score: np.ndarray
    forward: np.ndarray
    p_k: np.ndarray
    cuts: tuple
    # A cut at i starts the next segment at y[i], i.e. in first_year + i.


def fit_series(y, shape=0.5, rate=1.0, k_mean=1.0, minimum=20, k_max=4):
    y = np.asarray(y)
    if (y.ndim != 1 or not np.all(np.isfinite(y)) or np.any(y < 0)
            or np.any(y != np.floor(y))):
        raise ValueError("Annual counts must be a one-dimensional array of nonnegative integers.")
    if minimum < 1 or len(y) < minimum or k_max < 0 or min(shape, rate, k_mean) <= 0:
        raise ValueError("Invalid segment length, changepoint count, or prior.")
    y = y.astype(np.int64)
    n = len(y)
    k_max = min(k_max, n // minimum - 1)
    prefix = np.r_[0, y.cumsum()]
    end, start = np.tril_indices(n + 1, k=-minimum)
    total = prefix[end] - prefix[start]
    score = np.full((n + 1, n + 1), -np.inf)
    score[end, start] = (shape * log(rate) - gammaln(shape) + gammaln(shape + total)
                         - (shape + total) * np.log(rate + end - start))
    forward = np.full((k_max + 2, n + 1), -np.inf)
    best = np.full_like(forward, -np.inf)
    previous = np.zeros(forward.shape, dtype=int)
    forward[0, 0] = best[0, 0] = 0.0
    for j in range(1, k_max + 2):
        ends = slice(j * minimum, n + 1)
        starts = slice((j - 1) * minimum, n - minimum + 1)
        eligible = score[ends, starts]
        forward[j, ends] = logsumexp(eligible + forward[j - 1, starts], axis=1)
        paths = eligible + best[j - 1, starts]
        best[j, ends] = paths.max(axis=1)
        previous[j, ends] = np.argmax(paths, axis=1) + starts.start
    k = np.arange(k_max + 1)
    log_partitions = [log(comb(n - (i + 1) * minimum + i, i)) for i in range(k_max + 1)]
    weights = forward[1:, n] - log_partitions + k * log(k_mean) - gammaln(k + 1)
    p_k = np.exp(weights - logsumexp(weights))
    e = n
    selected = []
    for j in range(int(np.argmax(p_k)) + 1, 1, -1):
        e = int(previous[j, e])
        selected.append(e)
    return Fit(y, shape, rate, minimum, score, forward, p_k, tuple(reversed(selected)))


def segment_estimates(fit, first_year):
    boundaries = (0, *fit.cuts, len(fit.y))
    records, ratios = [], []
    prior_segment = None
    for s, e in zip(boundaries, boundaries[1:]):
        count = int(fit.y[s:e].sum())
        a, b = fit.shape + count, fit.rate + e - s
        low, high = gamma.ppf([0.025, 0.975], a, scale=1 / b)
        records.append(dict(start=first_year + s, end=first_year + e - 1, records=count,
                            mean=a / b, lower95=low, upper95=high))
        if prior_segment is not None:
            a0, b0 = prior_segment
            lo, mid, hi = betaprime.ppf([.025, .5, .975], a, a0, scale=b0 / b)
            ratios.append(dict(change_year=first_year + s, ratio_median=mid,
                               lower95=lo, upper95=hi))
        prior_segment = a, b
    return records, ratios


def posterior_draws(fit, rng, size):
    """Sample K, earlier boundaries conditional on the remaining prefix, and segment rates."""
    n = len(fit.y)
    prefix = np.r_[0, fit.y.cumsum()]
    counts = rng.choice(len(fit.p_k), size=size, p=fit.p_k)
    cuts = []
    rates = np.empty((size, n))
    cdfs = {}
    for i, k in enumerate(counts):
        e = n
        breaks = []
        for j in range(int(k) + 1, 1, -1):
            start_min = (j - 1) * fit.minimum
            if (j, e) not in cdfs:
                eligible = slice(start_min, e - fit.minimum + 1)
                weights = fit.forward[j - 1, eligible] + fit.score[e, eligible]
                cdf = np.cumsum(np.exp(weights - logsumexp(weights)))
                cdf[-1] = 1.0
                cdfs[j, e] = cdf
            e = start_min + int(np.searchsorted(cdfs[j, e], rng.random(), side="right"))
            breaks.append(e)
        ordered = tuple(reversed(breaks))
        cuts.append(ordered)
        bounds = np.array((0, *ordered, n))
        lengths = np.diff(bounds)
        sampled = rng.gamma(fit.shape + np.diff(prefix[bounds]), 1 / (fit.rate + lengths))
        rates[i] = np.repeat(sampled, lengths)
    return cuts, rates
