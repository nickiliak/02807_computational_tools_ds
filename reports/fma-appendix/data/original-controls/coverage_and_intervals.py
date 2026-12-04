"""Render A7, A14 and A15 from their archived counts and confidence intervals."""
import argparse
import csv
import json
from pathlib import Path
import subprocess


import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

if __name__ == "__main__":
    plt.switch_backend("Agg")

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent.parent / "figures"
EXACT, LSH, CORRECT, FALSE = "#1764AA", "#00866B", "#00866B", "#DC6818"
INK, GRID = "#293945", "#DEE5E8"
SOURCES = {
    "coverage-conditions.csv": ("bcdff97774ff8431b52efc014f8c49e494f7e0a5", "experiments/full_length/conditions.csv"),
    "unknown-songs.json": ("d15e8e937472d5cb7b0f3597f58407aee9fc7d62", "reports/unknown-songs.json"),
    "runner-up-margin.json": ("c897de3728d60c47fda5271449b8166aa09cd01b", "reports/runner-up-margin.json"),
}
plt.rcParams.update(
    {
        "pdf.fonttype": 42,
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#9AABB2",
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
    }
)


def save(fig, name):
    fig.savefig(FIGURES / name, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def build_coverage():
    with (HERE / "coverage-conditions.csv").open(newline="", encoding="utf-8") as file:
        rows = [r for r in csv.DictReader(file) if r["known"] == "1" and float(r["rule"]) == 0.02]
    labels = {"clean": "Clean", "slow": "0.90× speed", "fast": "1.10× speed", "fast_crowd_-5": "1.10× + crowd −5 dB"}

    def label(name):
        if name in labels:
            return labels[name]
        family, snr = name.split("_")
        return f"{family.capitalize()} {int(snr):+d} dB".replace("+0", "0").replace("-", "−")

    ordered = [r["condition"] for r in rows if r["region"] == "inside"]
    assert len(set(ordered)) == 13 and len(rows) == 26
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.98), sharey=True)
    fig.subplots_adjust(left=0.245, right=0.98, top=0.88, bottom=0.18, wspace=0.07)
    color = LinearSegmentedColormap.from_list("correct", ["#F0F8F5", "#A9DACE", "#399D82", "#005841"])
    for ax, region, letter in zip(axes, ["inside", "outside"], ["a", "b"]):
        data = {r["condition"]: r for r in rows if r["region"] == region}
        for i, name in enumerate(ordered):
            assert int(data[name]["songs"]) == 12 and int(data[name]["clips"]) == 36
            for j, mode in enumerate(["excerpt", "extended"]):
                n = int(data[name][mode + "_correct"])
                rgb = color(n / 36)
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=rgb, edgecolor="white", lw=0.4))
                # Choose a contrasting label from the sRGB luminance of the actual cell.
                ch = [t / 12.92 if t <= 0.04045 else ((t + 0.055) / 1.055) ** 2.4 for t in rgb[:3]]
                lum = 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
                ax.text(
                    j,
                    i,
                    str(n),
                    ha="center",
                    va="center",
                    color="white" if lum < 0.209 else "#10231D",
                    fontsize=8.5,
                    weight="bold",
                )
        ax.set(
            xlim=(-0.5, 1.5),
            ylim=(12.5, -0.5),
            xticks=[0, 1],
            xticklabels=["Excerpts", "Extended"],
            yticks=range(13),
            yticklabels=[label(s) for s in ordered],
        )
        ax.set_title(
            f"({letter}) {region.capitalize()} the original excerpt", loc="center", fontsize=9.0, weight="bold", pad=9
        )
        ax.tick_params(length=0, pad=4)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.text(0.245, 0.079, "Correct titles per 36 clips", fontsize=8, weight="bold", va="center")
    for j in range(72):
        fig.add_artist(
            Rectangle(
                (0.59 + j * 0.0048, 0.073),
                0.00485,
                0.017,
                transform=fig.transFigure,
                facecolor=color(j / 71),
                edgecolor="none",
            )
        )
    for n in (0, 18, 36):
        fig.text(0.59 + n * 0.0096, 0.058, str(n), fontsize=7, va="top", ha="center")
    fig.text(0.245, 0.012, "Music-to-noise ratio: −5 dB means the noise was 5 dB louder than the music.", fontsize=7.6)
    return fig


def coverage():
    fig = build_coverage()
    save(fig, "coverage.pdf")


def score_only():
    data = json.loads((HERE / "unknown-songs.json").read_text())
    rows = {(r["method"], r["metric"]): r for r in data["evaluation"] if r["family"] == "all"}
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 1.99), sharey=True)
    fig.subplots_adjust(left=0.20, right=0.975, bottom=0.28, top=0.72, wspace=0.22)
    fig.text(0.20, 0.925, "Marker = observed rate     Capped line = 95% confidence interval", fontsize=7.7)
    for i, (ax, metric, title, limits, ticks) in enumerate(
        zip(
            axes,
            ["correct known acceptance", "unknown false acceptance"],
            ["(a) Correct titles · present clips", "(b) False accepts · absent clips"],
            [(46.8, 53.7), (0.0, 1.6)],
            [[47, 49, 51, 53], [0, 0.5, 1, 1.5]],
        )
    ):
        ax.set_title(title, fontsize=8.5, weight="bold", loc="left", pad=10)
        if i == 1:
            ax.axvline(100 * data["development_false_acceptance_target"], ymax=0.895, ls="--", color="#687782", lw=0.8)
            ax.text(1.02, 1.70, "1% development target", fontsize=7.0, va="center", ha="center", color="#4B5864")
        for y, (method, c, m) in enumerate([("lsh", LSH, "D"), ("exact", EXACT, "o")]):
            row = rows[method, metric]
            lower, point, upper = [100 * row[k] for k in ("lower", "rate", "upper")]
            assert row["queries"] == 1024 and row["tracks"] == 512
            ax.errorbar(
                point,
                y,
                xerr=[[point - lower], [upper - point]],
                fmt=m,
                color=c,
                ms=4.5,
                capsize=3,
                elinewidth=1.3,
                capthick=1,
            )
            ax.text(
                point,
                y + 0.21,
                f"{point:.2f}%  [{lower:.2f}, {upper:.2f}]",
                color=c,
                va="bottom",
                ha="center",
                fontsize=7.2,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.4},
                zorder=4,
            )
        ax.set(
            xlim=limits,
            xticks=ticks,
            yticks=[0, 1],
            yticklabels=["Accuracy-first LSH", "Exact cosine"],
            ylim=(-0.40, 1.78),
            xlabel="Percent of clips",
        )
        ax.tick_params(length=0, pad=3.5)
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    save(fig, "score-only-rejection.pdf")


def paired():
    data = json.loads((HERE / "runner-up-margin.json").read_text())["paired_test_comparison"]["all"]
    fig, ax = plt.subplots(figsize=(7.1, 1.95))
    fig.subplots_adjust(left=0.235, right=0.69, top=0.88, bottom=0.29)
    ax.axvline(0, ymax=0.84, color="#73828B", lw=0.8, ls="--")
    ax.text(0, 1.47, "No change", ha="center", va="bottom", fontsize=7.2, color="#57636C")
    for y, key, color, mark in [
        (1, "known_correct_acceptance", CORRECT, "D"),
        (0, "unknown_false_acceptance", FALSE, "s"),
    ]:
        row = data[key]
        lower, upper = row["paired_track_bootstrap_95_percentage_points"]
        point = row["margin_minus_score_percentage_points"]
        ax.errorbar(
            point, y, xerr=[[point - lower], [upper - point]], fmt=mark, color=color, ms=5, capsize=3, elinewidth=1.4
        )
        ax.text(
            1.04,
            y,
            f"{point:+.2f}  [{lower:+.2f}, {upper:+.2f}]",
            transform=ax.get_yaxis_transform(),
            ha="left",
            va="center",
            fontsize=8.5,
            color=color,
        )
    fig.text(0.235, 0.923, "Marker = paired change     Capped line = 95% song-bootstrap interval", fontsize=7.6)
    ax.text(1.04, 1.53, "Change [95% interval]", transform=ax.get_yaxis_transform(), fontsize=8, weight="bold")
    ax.set(
        xlim=(-1, 22.5),
        ylim=(-0.53, 1.69),
        xticks=[0, 5, 10, 15, 20],
        yticks=[0, 1],
        yticklabels=["Absent song\nfalsely accepted", "Present song\ncorrectly accepted"],
        xlabel="Change with the score-and-gap rule (percentage points)",
    )
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.tick_params(length=0, pad=3.5)
    ax.set_axisbelow(True)
    save(fig, "paired-runner-up.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="Refresh bundled evidence from its pinned Git commits.")
    cfg = parser.parse_args()
    if cfg.repo:
        for local, (commit, path) in SOURCES.items():
            (HERE / local).write_bytes(
                subprocess.check_output(["git", "-C", str(cfg.repo), "show", f"{commit}:{path}"])
            )
    coverage()
    score_only()
    paired()
