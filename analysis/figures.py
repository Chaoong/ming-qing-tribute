"""Regenerate the seven study figures with English labels, using the calculated summaries."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .series import GROUPS, WINDOWS

INK = "#183047"
BLUE = "#136f83"
RED = "#ae503b"


def save(fig, path):
    fig.savefig(path, dpi=145, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def plot_all(out, annual, models, ratios, settings, simulations):
    dest = out / "figures"
    dest.mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.labelcolor": INK, "text.color": INK, "axes.titlecolor": INK})
    by_series = {}
    for row in annual:
        by_series.setdefault((row["dynasty"], row["group"]), []).append(row)

    for number, (dynasty, groups) in enumerate(GROUPS.items(), 1):
        fig, axes = plt.subplots(len(groups), 1, sharex=True, figsize=(8.3, 1.25 * len(groups) + 1.1),
                                 layout="constrained")
        for ax, group in zip(axes, groups):
            rows = by_series[dynasty, group]
            years = [r["year"] for r in rows]
            ax.bar(years, [r["y_t"] for r in rows], color="#a9b1b5", width=1, label="Annual records")
            ax.fill_between(years, [r["lower95"] for r in rows], [r["upper95"] for r in rows],
                            color="#add8db", alpha=.65, label="95% credible interval")
            ax.plot(years, [r["rate_median"] for r in rows], color=BLUE, lw=1.4, label="Posterior median")
            ax.set_title(group, loc="left", fontsize=10)
            ax.set_ylim(bottom=0)
        axes[0].legend(ncol=3, fontsize=8, loc="upper right", frameon=False)
        axes[-1].set_xlabel("Calendar year")
        axes[-1].set_xlim(WINDOWS[dynasty])
        fig.supylabel("Records per year")
        fig.suptitle(f"{dynasty} tributary records and estimated annual intensity")
        save(fig, dest / f"figure{number}_{dynasty.lower()}_intensity.png")

    probs = np.array([[r[f"p{k}"] for k in range(5)] for r in models])
    fig, ax = plt.subplots(figsize=(7.3, 5.5), layout="constrained")
    image = ax.imshow(probs, aspect="auto", cmap="Blues", vmin=0, vmax=1)
    for i, values in enumerate(probs):
        for k, p in enumerate(values):
            ax.text(k, i, f"{p:.3f}", ha="center", va="center", color="white" if p > .55 else INK)
    ax.set(yticks=range(len(models)), yticklabels=[f"{r['dynasty']} / {r['group']}" for r in models],
           xticks=range(5), xlabel="Number of change points", title="Posterior distribution of the number of changes")
    fig.colorbar(image, ax=ax, label="Probability", shrink=.75)
    save(fig, dest / "figure3_change_counts.png")

    markers = {("Ming", "Vietnam"): [(1407, "Occupation begins"), (1427, "Occupation ends")],
               ("Ming", "Champa"): [(1471, "Vijaya")],
               ("Qing", "Siam"): [(1781, "Taksin embassy (post-fit)"), (1855, "Bowring Treaty")],
               ("Qing", "Korea"): [(1712, "Embassy departure"), (1735, "Selected change")]}
    fig, axes = plt.subplots(4, 1, figsize=(8.3, 7.2), layout="constrained")
    for ax, (key, events) in zip(axes, markers.items()):
        rows = by_series[key]
        ax.plot([r["year"] for r in rows], [r["p_change"] for r in rows], color=BLUE, lw=1.5)
        for (year, label), color in zip(events, [RED, "#775e94"]):
            ax.axvline(year, color=color, ls="--", lw=1, label=f"{year}  {label}")
        ax.set_title(" / ".join(key), loc="left", fontsize=10)
        ax.set_xlim(WINDOWS[key[0]])
        ax.set_ylim(bottom=0)
        ax.legend(loc="center left", bbox_to_anchor=(1.01, .5), frameon=False, fontsize=8)
    axes[-1].set_xlabel("Calendar year")
    fig.supylabel("Posterior probability of a change in the year")
    fig.suptitle("Change-point dates and selected historical events")
    save(fig, dest / "figure4_years_and_events.png")

    fig, ax = plt.subplots(figsize=(7.6, 3.6), layout="constrained")
    for i, r in enumerate(simulations):
        p = r["fraction"]
        ax.errorbar(i, p, yerr=[[p - r["lower95"]], [r["upper95"] - p]], fmt="o", color=BLUE, capsize=5)
        ax.annotate(f"{r['detections']}/{r['replicates']}", (i, p), xytext=(12, -1),
                    textcoords="offset points", va="center", fontsize=9)
    ax.set(xticks=range(4), xticklabels=["Constant\nPoisson", "True rate\ndecline", "Recording\ndecline",
                                         "Constant\noverdispersed"], xlim=(-.42, 3.53), ylim=(-.07, 1.08),
           ylabel="Fraction with P(any change) > 0.95", title="Detection in 480 simulated series")
    ax.grid(axis="y", alpha=.18)
    save(fig, dest / "figure5_simulations.png")

    chosen = [("Ming", "Vietnam"), ("Ming", "Ryukyu"), ("Qing", "Siam")]
    labels = {"default":"Main model", "source_group":"Grouped text", "annual_presence":"Annual presence",
              "short_texts":"Text ≤ 3,000 characters", "prior_a1_b1":"Gamma(1, 1)",
              "prior_a05_b05":"Gamma(0.5, 0.5)", "prior_K05":"Poisson mean 0.5",
              "prior_K2":"Poisson mean 2", "min15":"Minimum 15 years",
              "min30":"Minimum 30 years", "short_window":"Short window"}
    fig, axes = plt.subplots(1, 3, sharey=True, figsize=(9.4, 4.5), layout="constrained")
    for ax, key in zip(axes, chosen):
        for r in settings:
            if (r["dynasty"], r["group"]) != key or r["setting"] not in labels:
                continue
            i = list(labels).index(r["setting"])
            cuts = [int(v) for v in r["change_years"].split()]
            ax.scatter(cuts, [i] * len(cuts), color=BLUE, s=19)
        ax.set_title(" / ".join(key), fontsize=10)
        ax.set_xlim(WINDOWS[key[0]])
        ax.set_yticks(range(len(labels)), list(labels.values()))
        ax.grid(axis="y", alpha=.18)
    axes[0].invert_yaxis()
    fig.supxlabel("First year of the new segment")
    fig.suptitle("Selected changes under alternative specifications")
    save(fig, dest / "figure6_sensitivity.png")

    fig, ax = plt.subplots(figsize=(7.7, 3.8), layout="constrained")
    q = np.linspace(.2, 1, 101)
    for dynasty, group, year in [("Ming", "Korea", 1487), ("Qing", "Korea", 1665), ("Ming", "Champa", 1449)]:
        r = next(r for r in ratios if (r["dynasty"], r["group"], r["change_year"]) == (dynasty, group, year))
        ax.plot(q, r["ratio_median"] / q, label=f"{dynasty} {group}, {year} ({r['ratio_median']:.2f})", lw=2)
    ax.axhline(1, color="#808080", ls="--", lw=1)
    ax.legend(frameon=False, fontsize=8)
    ax.set(xlabel="Assumed recording probability ratio (after / before)",
           ylabel="Implied activity rate ratio", title="How a change in recording alters the implied activity ratio")
    save(fig, dest / "figure7_recording_probability.png")
