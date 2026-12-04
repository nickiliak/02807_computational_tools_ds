"""Plot the genre composition of each evaluation panel from the accompanying CSVs."""
import csv
from pathlib import Path


import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.transforms import blended_transform_factory

plt.switch_backend("Agg")

folder = Path(__file__).resolve().parent


def read_counts(filename):
    with (folder / filename).open(encoding="utf-8", newline="") as stream:
        return {row["genre"]: row for row in csv.DictReader(stream)}


closed = read_counts("closed-set-genres.csv")
opened = read_counts("scratchpad-open-set-genres.csv")
panels = [
    ("Medium catalogue", "tracks", closed, "catalogue_tracks"),
    ("Standard queries", "clips", closed, "standard_clips"),
    ("TikTok-like queries", "clips", closed, "tiktok_clips"),
    ("Open-set present songs", "songs", opened, "known_test_tracks"),
]
groups = ["Rock", "Electronic", "Experimental", "Hip-Hop", "Other 12 genres"]
colors = ["#235AA4", "#983C79", "#F2B84A", "#53C3AB", "#E5E9ED"]
plt.rcParams.update({"pdf.fonttype": 42, "font.size": 10, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(6.78, 1.753))
label_column = blended_transform_factory(fig.transFigure, ax.transData)
for y, (name, unit, rows, key) in enumerate(panels):
    total = sum(int(r[key]) for r in rows.values())
    counts = [int(rows[g][key]) for g in groups[:-1]]
    counts.append(total - sum(counts))
    left = 0
    for i, count in enumerate(counts):
        share = 100 * count / total
        ax.barh(y, share, left=left, height=0.67, color=colors[i], edgecolor="white", linewidth=0.8)
        ax.text(
            left + share / 2,
            y,
            f"{share:.1f}%",
            ha="center",
            va="center",
            color="white" if i <= 1 else "#233138",
            fontsize=7.8,
        )
        left += share
    ax.text(0.045, y, name, transform=label_column, ha="left", va="center", fontsize=9)
    ax.text(101.6, y, f"{total:,} {unit}", ha="left", va="center", fontsize=9)
ax.set(xlim=(0, 100), ylim=(3.5, -0.5))
ax.axis("off")
ax.legend(
    handles=[Patch(facecolor=c, label=g) for c, g in zip(colors, groups)],
    ncol=5,
    loc="lower center",
    bbox_to_anchor=(0.50, 1.00),
    frameon=False,
    handlelength=1.1,
    columnspacing=1.2,
    fontsize=8,
)
# Align the row labels inside the figure, with a separate column for the bars.
fig.subplots_adjust(left=0.284, right=0.84, top=0.833, bottom=0.019)
fig.savefig(folder.parent / "figures" / "genre-support.pdf", metadata={"CreationDate": None, "ModDate": None})
plt.close(fig)
