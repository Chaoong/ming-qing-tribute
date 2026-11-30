"""Comparisons against independent published benchmarks and small analytical examples."""
from itertools import combinations
from math import exp, factorial
import numpy as np
from scipy.integrate import quad
from scipy.special import gammaln, logsumexp
from scipy.stats import gamma, poisson

from .model import fit_series, posterior_draws
from .series import read_csv, write_csv


def math_checks():
    y = np.array([0, 1, 0, 3, 1, 1, 0, 2, 2, 4, 1, 0])
    minimum, a, b = 2, 0.5, 1.0
    fit = fit_series(y, minimum=minimum, k_max=3)
    short = y[:4]
    integral = quad(lambda x: poisson.pmf(short, x).prod() * gamma.pdf(x, a, scale=1 / b),
                    0, np.inf, epsabs=1e-14)[0]
    from_score = exp(fit.score[4, 0] - gammaln(short + 1).sum())
    if not np.isclose(integral, from_score, rtol=1e-9, atol=1e-14):
        raise ValueError("Numerical integration disagrees with the segment score.")
    weights = []
    for k in range(4):
        scores = []
        for cuts in combinations(range(1, len(y)), k):
            edges = (0, *cuts, len(y))
            if min(np.diff(edges)) < minimum:
                continue
            value = 0.0
            for left, right in zip(edges, edges[1:]):
                shape = a + y[left:right].sum()
                value += a * np.log(b) - gammaln(a) + gammaln(shape) - shape * np.log(b + right - left)
            scores.append(value)
        weights.append(logsumexp(scores) - np.log(len(scores)) - np.log(factorial(k)))
    exhaustive = np.exp(weights - logsumexp(weights))
    if not np.allclose(fit.p_k, exhaustive, rtol=1e-12, atol=1e-14):
        raise ValueError("Exhaustive posterior differs from the dynamic program.")
    cuts1, rates1 = posterior_draws(fit, np.random.default_rng(531), 30)
    cuts2, rates2 = posterior_draws(fit, np.random.default_rng(531), 30)
    if cuts1 != cuts2 or not np.array_equal(rates1, rates2):
        raise ValueError("Fixed-seed posterior draws are not reproducible.")
    return {"numerical_integration": True, "exhaustive_partitions": True, "fixed_seed": True}


def verify_tables(reference, samples, models, segments, out):
    by_series = {(r["dynasty"], r["group"]): r for r in samples}
    by_model = {(r["dynasty"], r["group"]): r for r in models}
    by_segment = {(r["dynasty"], r["group"], r["start"]): r for r in segments}
    checks = []

    def compare(table, key, field, actual, printed, decimal=False):
        if printed.startswith(">"):
            passed = actual > float(printed[1:])
        elif decimal:
            passed = abs(actual - float(printed)) <= 0.000500000001
        else:
            passed = str(actual) == printed
        checks.append(dict(table=table, series=" / ".join(map(str, key)), field=field,
                           calculated=actual, printed=printed, passed=bool(passed)))

    ref_series = read_csv(reference / "paper_series.csv")
    if set(by_series) != {(r["dynasty"], r["group"]) for r in ref_series}:
        raise ValueError("The set of calculated series differs from Table 1.")
    for row in ref_series:
        key = row["dynasty"], row["group"]
        for f in ("records", "source_groups", "positive_years", "first_record", "last_record"):
            compare("1", key, f, by_series[key][f], row[f])
        for f in ("p_any", "selected_k", "p_selected", "change_years"):
            compare("2", key, f, by_model[key][f], row[f], f in ("p_any", "p_selected"))
        for i in range(5):
            f = f"p{i}"
            compare("Figure 3", key, f, by_model[key][f], row[f], True)
    for row in read_csv(reference / "paper_segments.csv"):
        key = row["dynasty"], row["group"], int(row["start"])
        for f in ("end", "records", "mean", "lower95", "upper95"):
            compare("3", key, f, by_segment[key][f], row[f], f in ("mean", "lower95", "upper95"))
    write_csv(out / "paper_checks.csv", checks)
    if not all(r["passed"] for r in checks):
        raise ValueError(f"Printed-value check failed. See {out / 'paper_checks.csv'}")
    return len(checks)
