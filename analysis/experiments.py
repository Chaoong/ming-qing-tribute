"""Posterior uncertainty, alternative specifications, and the four simulation designs."""
import math
import numpy as np
from scipy.stats import beta

from .model import fit_series, posterior_draws
from .series import WINDOWS, read_csv, write_csv


def prior_cuts(length, rng, size=15000, minimum=20, k_max=4):
    """Sample uniform admissible cuts given K using the stars-and-bars representation."""
    ks = np.arange(min(k_max, length // minimum - 1) + 1)
    weights = np.array([1 / math.factorial(k) for k in ks])
    counts = rng.choice(ks, size=size, p=weights / weights.sum())
    draws = []
    for k in counts:
        slack = length - (k + 1) * minimum
        bars = np.sort(rng.choice(slack + k, size=k, replace=False))
        draws.append(tuple(bars + minimum * np.arange(1, k + 1) - np.arange(k)))
    return draws


def near(draws, year, first_year):
    return sum(any(abs(first_year + s - year) <= 10 for s in cuts) for cuts in draws) / len(draws)


def uncertainty(fits, reference, out):
    annual, intervals, diagnostics, anchors = [], [], [], []
    ref_intervals = {(r["dynasty"], r["group"], int(r["order"])): r
                     for r in read_csv(reference / "paper_date_intervals.csv")}
    ref_anchors = read_csv(reference / "paper_anchors.csv")
    prior_rng = np.random.default_rng(841726)
    priors = {d: prior_cuts(last - first + 1, prior_rng)
              for d, (first, last) in WINDOWS.items()}
    for index, ((dynasty, group), fit) in enumerate(fits.items()):
        first = WINDOWS[dynasty][0]
        key = dict(dynasty=dynasty, group=group)
        rng = np.random.default_rng(20261007 + index)
        draws, rates = posterior_draws(fit, rng, 3000)
        indicators = np.zeros(len(fit.y), dtype=int)
        for cuts in draws:
            for s in cuts:
                indicators[s] += 1
        lo, mid, hi = np.quantile(rates, [.025, .5, .975], axis=0)
        for i, y in enumerate(fit.y):
            annual.append(dict(**key, year=first + i, y_t=int(y), rate_median=mid[i],
                               lower95=lo[i], upper95=hi[i], p_change=indicators[i] / len(draws)))
        if fit.cuts:
            same_k = np.array([c for c in draws if len(c) == len(fit.cuts)])
            bounds = np.quantile(same_k + first, [.025, .975], axis=0, method="inverted_cdf")
            for i, s in enumerate(fit.cuts):
                expected = ref_intervals[dynasty, group, i + 1]
                intervals.append(dict(**key, order=i + 1, selected_year=first + s,
                                      conditional_draws=len(same_k), lower95=int(bounds[0, i]),
                                      upper95=int(bounds[1, i]), paper_lower95=expected["lower95"],
                                      paper_upper95=expected["upper95"]))
        # Compare the same discrepancy in each replicate with its draw-specific fitted mean.
        rep = rng.poisson(rates)
        rep_disp = ((rep - rates) ** 2 / rates).sum(axis=1)
        obs_disp = ((fit.y - rates) ** 2 / rates).sum(axis=1)
        n_zero = int(np.count_nonzero(fit.y == 0))
        diagnostics.append(dict(**key, observed_zero_years=n_zero,
                                p_more_zero_years=np.mean((rep == 0).sum(axis=1) > n_zero),
                                p_greater_pearson=np.mean(rep_disp > obs_disp)))
        for row in ref_anchors:
            if (row["dynasty"], row["group"]) != (dynasty, group):
                continue
            h = int(row["year"])
            nearest = min((first + c for c in fit.cuts), key=lambda c: abs(c - h), default="")
            anchors.append(dict(**row, nearest_selected=nearest, posterior=near(draws, h, first),
                                prior=near(priors[dynasty], h, first)))
    write_csv(out / "annual_posterior.csv", annual)
    write_csv(out / "date_intervals_A1.csv", intervals)
    write_csv(out / "historical_anchors.csv", anchors)
    write_csv(out / "predictive_checks.csv", diagnostics)
    return annual


def sensitivities(series, fits, out, ming_short_end):
    settings = [
        ("default", "y_t", {}), ("source_group", "source_groups", {}),
        ("annual_presence", "annual_presence", {}), ("short_texts", "short_text_rows", {}),
        ("prior_a1_b1", "y_t", {"shape": 1}), ("prior_a05_b05", "y_t", {"rate": .5}),
        ("prior_K05", "y_t", {"k_mean": .5}), ("prior_K2", "y_t", {"k_mean": 2}),
        ("min15", "y_t", {"minimum": 15}), ("min30", "y_t", {"minimum": 30}),
        ("short_window", "y_t", {}), ("cap6", "y_t", {"k_max": 6}),
    ]
    results, stability = [], []
    for (dynasty, group), rows in series.items():
        first = rows[0]["year"]
        alternatives = []
        for name, field, opts in settings:
            sample = rows
            if name == "short_window":
                last = ming_short_end if dynasty == "Ming" else 1850
                sample = [r for r in rows if r["year"] <= last]
            fit = fits[dynasty, group] if name == "default" else fit_series([r[field] for r in sample], **opts)
            years = [first + cut for cut in fit.cuts]
            results.append(dict(dynasty=dynasty, group=group, setting=name, start=first,
                                end=sample[-1]["year"], outcome=field, records=int(fit.y.sum()),
                                selected_k=len(years), change_years=" ".join(map(str, years)),
                                p_any=1 - fit.p_k[0], p_selected=fit.p_k[len(years)],
                                p_k=" ".join(format(p, ".12g") for p in fit.p_k)))
            if name not in ("default", "short_window", "annual_presence", "cap6"):
                alternatives.append(years)
        for s in fits[dynasty, group].cuts:
            year = first + s
            matches = sum(any(abs(c - year) <= 10 for c in years) for years in alternatives)
            stability.append(dict(dynasty=dynasty, group=group, main_cut=year,
                                  settings_with_cut_within_10=matches, settings=len(alternatives)))
    write_csv(out / "sensitivity.csv", results)
    write_csv(out / "stability.csv", stability)
    return results


def simulate(reference, out):
    rng = np.random.default_rng(94072026)
    n, boundary = 258, 110
    step = np.r_[np.full(boundary, .8), np.full(n - boundary, .2)]
    recording = np.r_[np.ones(boundary), np.full(n - boundary, .25)]
    runs, summary = [], []
    for expected in read_csv(reference / "paper_simulations.csv"):
        name = expected["scenario"]
        total = int(expected["replicates"])
        detected = located = 0
        for i in range(total):
            if name == "constant_poisson":
                y = rng.poisson(.4, size=n)
            elif name == "true_rate_decline":
                y = rng.poisson(step)
            elif name == "recording_decline":
                y = rng.binomial(rng.poisson(.8, size=n), recording)
            elif name == "constant_overdispersed":
                y = rng.poisson(rng.gamma(.5, .8, size=n))
            else:
                raise ValueError(f"Unknown simulation scenario {name}")
            fit = fit_series(y)
            p = 1 - fit.p_k[0]
            hit = p > .95
            has_step = name in ("true_rate_decline", "recording_decline")
            nearby = bool(hit and has_step and any(abs(c - boundary) <= 10 for c in fit.cuts))
            detected += int(hit)
            located += int(nearby)
            runs.append(dict(scenario=name, replicate=i + 1, p_any=p, detected=bool(hit),
                             selected_k=len(fit.cuts), cuts_after_n_observations=" ".join(map(str, fit.cuts)),
                             detected_near_true_boundary=nearby if has_step else ""))
        lower = 0 if detected == 0 else beta.ppf(.025, detected, total - detected + 1)
        upper = 1 if detected == total else beta.ppf(.975, detected + 1, total - detected)
        summary.append(dict(scenario=name, replicates=total, detections=detected,
                            paper_detections=int(expected["detections"]), fraction=detected / total,
                            lower95=lower, upper95=upper, located=located if has_step else ""))
    write_csv(out / "simulation_runs.csv", runs)
    write_csv(out / "simulation_summary.csv", summary)
    return summary
