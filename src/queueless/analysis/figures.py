"""Accessible static research figures with scope and denominator captions."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BLUE = "#0072B2"
ORANGE = "#D55E00"


def generate_figures(
    frame, runs, results: dict, destination: Path, partition: str
) -> list[str]:
    destination.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "svg.hashsalt": "queueless-phase2-v1"})
    names = []
    caption = (
        f"research_v1 | {partition} | arrivals n={len(frame):,}; known waits n={frame.wait.notna().sum():,}\n"
        "Known-wait plots exclude censored waits; all records retained. No CI unless stated."
    )

    def save(fig, name, note=""):
        fig.text(0.02, 0.01, caption + ("\n" + note if note else ""), fontsize=8)
        fig.tight_layout(rect=(0, 0.13, 1, 1))
        for ext in ("png", "svg"):
            fig.savefig(
                destination / f"{name}.{ext}",
                dpi=180,
                metadata={"Date": None} if ext == "svg" else {},
            )
        plt.close(fig)
        names.append(name)

    x = np.sort(frame.wait.dropna().to_numpy())
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
    axs[0].hist(x, bins=60, color=BLUE)
    axs[0].set(
        xlabel="Known wait (minutes)",
        ylabel="Customers",
        title="Full-range known waits",
    )
    axs[1].plot(x, np.arange(1, len(x) + 1) / len(x), color=BLUE)
    axs[1].set(
        xlabel="Known wait (minutes)",
        ylabel="ECDF",
        title="Empirical cumulative probability",
    )
    save(fig, "01_wait_distribution")
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
    grouped = list(frame.groupby("family", sort=True))
    axs[0].boxplot(
        [g.wait.dropna() for _, g in grouped],
        tick_labels=[k for k, _ in grouped],
        showfliers=True,
    )
    axs[0].tick_params(axis="x", rotation=65)
    axs[0].set(ylabel="Known wait (minutes)", title="Full range; outliers retained")
    axs[1].plot(x, (len(x) - np.arange(len(x))) / len(x), color=BLUE)
    axs[1].set_yscale("log")
    axs[1].set(
        xlabel="Known wait (minutes)",
        ylabel="Exceedance probability (log scale)",
        title="Known-wait tail",
    )
    save(fig, "02_scenario_tail")
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
    known = frame.loc[frame.wait.notna()]
    plot = axs[0].hexbin(known.queue, known.wait, gridsize=35, mincnt=1, cmap="cividis")
    fig.colorbar(plot, ax=axs[0], label="Customers/bin")
    axs[0].set(
        xlabel="Queue length at arrival (customers)", ylabel="Known wait (minutes)"
    )
    axs[1].scatter(known.rho, known.wait, s=2, alpha=0.15, color=BLUE, rasterized=True)
    axs[1].axvline(1, color=ORANGE, linestyle="--")
    axs[1].set(
        xlabel="Instantaneous offered load (dimensionless)",
        ylabel="Known wait (minutes)",
    )
    save(
        fig,
        "03_state_and_load",
        "Load uses simulator truth; snapshots do not summarize prior congestion.",
    )
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
    for active, g in frame.groupby("active"):
        by = g.groupby("arrival_band").busy.mean()
        axs[0].plot(by.index * 30, by, label=f"operational={active}")
    axs[0].legend()
    axs[0].set(
        xlabel="Arrival band start (minutes since opening)",
        ylabel="Mean busy counters at arrivals",
    )
    rates = (
        frame.assign(censored=frame.status == "waiting")
        .groupby("family")
        .censored.mean()
    )
    axs[1].bar(rates.index, rates * 100, color=ORANGE)
    axs[1].tick_params(axis="x", rotation=65)
    axs[1].set(ylabel="Waiting-censored (% of all arrivals)")
    save(
        fig,
        "04_counters_censoring",
        "Counter averages are arrival-weighted, not time-weighted utilization.",
    )
    fig, axs = plt.subplots(1, 2, figsize=(11, 5))
    for key in ("normal_weekday-A/0", "understaffing-D/0"):
        curve = results["survival"].get(key, {})
        if curve.get("supported"):
            axs[0].step(
                curve["grid_minutes"],
                curve["survival"],
                where="post",
                label=f"{key}, n={curve['rows']}, runs={curve['runs']}",
            )
            axs[0].fill_between(
                curve["grid_minutes"],
                np.array(curve["ci95_lower"], dtype=float),
                np.array(curve["ci95_upper"], dtype=float),
                alpha=0.15,
            )
    if axs[0].get_legend_handles_labels()[0]:
        axs[0].legend(fontsize=8)
    axs[0].set(
        xlabel="Wait duration (minutes)",
        ylabel="P(wait > t)",
        title="First 30-minute arrival band; illustrative strata",
    )
    restricted = results["restricted"]["15"]
    keys = list(restricted)
    vals = [restricted[k]["equal_run"]["estimate"] for k in keys]
    axs[1].bar(range(len(keys)), vals, color=BLUE)
    axs[1].set_xticks(range(len(keys)), keys, rotation=90, fontsize=6)
    axs[1].set(ylabel="Equal-run restricted wait (minutes)")
    save(
        fig,
        "05_survival_restricted",
        "KM at declared display grid; conditional censoring assumption unverified. Pointwise run-bootstrap bands; undefined bands omitted.\nRestricted cohort: 15 minutes potential follow-up, 15 runs/configuration; eligibility counts and full follow-up maxima in evidence.",
    )
    fig, axs = plt.subplots(1, 2, figsize=(11, 5))
    columns = ["queue", "active", "busy", "rho", "wait"]
    matrix = frame[columns].corr(method="spearman")
    im = axs[0].imshow(matrix, vmin=-1, vmax=1, cmap="coolwarm")
    fig.colorbar(im, ax=axs[0], label="Spearman association")
    axs[0].set_xticks(range(5), columns)
    axs[0].set_yticks(range(5), columns)
    axs[0].set_title("Retrospective pairwise associations")
    contrasts = results["contrasts"]
    for i, (_key, c) in enumerate(contrasts.items()):
        if c.get("ci95"):
            axs[1].plot(c["ci95"], [i, i], color=BLUE)
            axs[1].scatter(c["difference_minutes"], i, color=ORANGE)
    axs[1].set_yticks(range(len(contrasts)), list(contrasts))
    axs[1].axvline(0, color="gray")
    axs[1].set(
        xlabel="Burst minus normal mean known wait (minutes)",
        title="Independent-run 95% bootstrap intervals",
    )
    save(
        fig,
        "06_associations_contrasts",
        "Associations use pairwise available observations; no causal inference or feature selection.",
    )
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8))
    service = frame.service.dropna()
    axs[0].hist(service, bins=60, color=BLUE)
    axs[0].set(
        xlabel="Completed service duration (minutes)",
        ylabel="Customers",
        title=f"Completed services n={len(service):,}",
    )
    burst = frame.loc[frame.family == "arrival_burst"]
    for variant, g in burst.groupby("variant"):
        means = g.groupby("arrival_band").wait.mean()
        axs[1].plot(means.index * 30, means, label=variant)
    if axs[1].get_legend_handles_labels()[0]:
        axs[1].legend()
    axs[1].set(
        xlabel="Arrival band start (minutes)",
        ylabel="Mean known wait (minutes)",
        title="Burst transients; customer-weighted",
    )
    save(
        fig,
        "07_service_transients",
        "Service distribution conditions on completed service; transient means omit waiting-censored targets.",
    )
    return names
