"""Build the supplementary figure with matplotlib and the three files beside this script."""

import csv
import json
from pathlib import Path


import matplotlib.pyplot as plt

plt.switch_backend("Agg")

FOLDER = Path(__file__).resolve().parent
TEAL = "#00866B"
INK = "#36454F"
GRID = "#D2DADD"


def read_rows(name):
    with (FOLDER / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    case = json.loads((FOLDER / "example.json").read_text(encoding="utf-8"))
    bins = read_rows("waveform.csv")
    pairs = read_rows("medium-links.csv")
    assert len(pairs) == 8
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 8,
            "pdf.fonttype": 42,
            "text.color": INK,
            "xtick.color": INK,
            "ytick.color": INK,
        }
    )
    fig = plt.figure(figsize=(7.1, 4.55))
    fig.text(0.006, 0.952, "(a) Waveforms from two archive IDs", fontsize=11, weight="bold")
    fig.text(
        0.006,
        0.902,
        "Marco Trovatello, Be Sweet  ·  Shading shows audio amplitude. The bar above each waveform spans the query or matched window.",
        fontsize=7.6,
    )
    times = [int(row["start_sample"]) / case["sample_rate"] for row in bins]
    times.append(int(bins[-1]["end_sample"]) / case["sample_rate"])
    channels = [
        ("source", case["source_id"], case["query_start_s"], INK, "Source", 0.771),
        ("returned", case["returned_id"], case["reference_start_s"], TEAL, "Returned", 0.647),
    ]
    for key, track, start, color, label, bottom in channels:
        ax = fig.add_axes([0.259, bottom, 0.722, 0.111])
        lower = [int(row[f"{key}_min"]) / 32768 for row in bins]
        upper = [int(row[f"{key}_max"]) / 32768 for row in bins]
        ax.fill_between(times, lower + lower[-1:], upper + upper[-1:], step="post", linewidth=0, color=color)
        ax.plot([start, start + case["window_length_s"]], [1.01, 1.01], color=color, lw=2.2, solid_capstyle="butt")
        ax.set(xlim=(0, times[-1]), ylim=(-1.0, 1.16))
        ax.axis("off")
        fig.text(0.006, bottom + 0.066, f"{label} ID {track}", weight="bold", color=color, fontsize=8.5)
        fig.text(
            0.006,
            bottom + 0.018,
            f"{'Query' if key == 'source' else 'Match'} {start:.2f}–{start + case['window_length_s']:.2f} s",
            color=color,
            fontsize=8,
        )
    ticks = fig.add_axes([0.259, 0.63, 0.722, 0.02])
    ticks.set(
        xlim=(0, times[-1]),
        xticks=[0, 5, 10, 15, 20, 25, 30],
        xticklabels=["0 s", "5", "10", "15", "20", "25", "30 s"],
        yticks=[],
    )
    ticks.tick_params(length=2.5, width=0.6, pad=2, labelsize=7.5)
    for spine in ticks.spines.values():
        spine.set_visible(False)
    fig.text(0.006, 0.512, "(b) Medium DBSCAN links", fontsize=11, weight="bold")
    fig.text(
        0.006,
        0.463,
        "Eight of 316 linked pairs. Each dot marks the strongest window cosine for that pair.",
        fontsize=8.5,
    )
    left, right, score_left = 0.006, 0.348, 0.699
    for pos, heading in [(left, "First track"), (right, "Linked track"), (score_left, "Strongest window cosine")]:
        fig.text(pos, 0.405, heading, fontsize=8.2, weight="bold")
    lower_y = 0.045
    gap = 0.044
    scores = fig.add_axes([score_left, lower_y - 0.012, 0.222, gap * 7 + 0.045])
    scores.set(
        xlim=(0.9, 1.002), ylim=(-0.18, 7.72), xticks=[0.9, 0.95, 1], xticklabels=[".90", ".95", "1.00"], yticks=[]
    )
    scores.tick_params(length=0, pad=1, labelsize=7)
    for spine in scores.spines.values():
        spine.set_visible(False)
    for tick in [0.9, 0.95, 1]:
        scores.axvline(tick, lw=0.5, color=GRID, zorder=-1)
    for i, row in enumerate(pairs):
        point = 7 - i
        y = fig.transFigure.inverted().transform(scores.transData.transform((0.9, point)))[1]
        for x, suffix in [(left, "a"), (right, "b")]:
            fig.text(x, y + 0.009, row[f"title_{suffix}"], fontsize=7.25, va="center")
            fig.text(x, y - 0.012, row[f"artist_{suffix}"], fontsize=6.5, va="center")
        score = float(row["max_similarity"])
        scores.hlines(point, 0.9, score, color=GRID, lw=1.05, capstyle="butt", zorder=1)
        scores.plot(score, point, "o", ms=4.4, color=TEAL, markeredgewidth=0, clip_on=False, zorder=3)
        fig.text(0.997, y, f"{score:.6f}", fontsize=7.0, ha="right", va="center")
    output = FOLDER.parents[1] / "figures" / "recording-links.pdf"
    fig.savefig(
        output,
        metadata={
            "Title": "Identical recording samples and DBSCAN-linked track pairs",
            "CreationDate": None,
            "ModDate": None,
        },
    )
    plt.close(fig)


if __name__ == "__main__":
    main()
