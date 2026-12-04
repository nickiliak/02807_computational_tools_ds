"""Rebuild both vector figures from the accompanying archived evidence files."""
import csv
import json
from pathlib import Path


import matplotlib.pyplot as plt
import numpy as np

plt.switch_backend("Agg")


HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent.parent / "figures"
FUSION = "#B33B81"
INK, TEAL, ORANGE, PURPLE = "#36454F", "#00866B", "#DC6818", "#7546AE"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "pdf.fonttype": 42,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.edgecolor": "#BAC3C7",
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def save(fig, filename):
    fig.savefig(FIGURES / filename, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def landmark_figure():
    study = json.loads((HERE / "landmark-results.json").read_text())
    fig, (closed, ax) = plt.subplots(1, 2, figsize=(7.1, 2.50), gridspec_kw={"width_ratios": [0.80, 1.32]})
    fig.subplots_adjust(left=0.025, right=0.976, bottom=0.25, top=0.82, wspace=0.39)
    closed.set_title("(a) Forced-answer retrieval", weight="bold", fontsize=9, loc="left", pad=11)
    forced = {r["method"]: r["test"] for r in study["runs"] if r["target"] is None}
    points = [
        ("LSH first", forced["cosine"]["closed_top1"], TEAL),
        ("Reranked first", forced["fusion"]["closed_top1"], FUSION),
        ("In five", study["top5"], "#647483"),
    ]
    for y, (name, value, color) in enumerate(reversed(points)):
        closed.barh(y, value, height=0.34, color=color)
        closed.text(0, y + 0.22, name, fontsize=8, va="bottom")
        closed.text(value - 8, y, f"{value}/512", ha="right", va="center", fontsize=7.6, color="white", weight="bold")
    closed.set(yticks=[], ylim=(-0.49, 2.66), xlim=(0, 512), xticks=[0, 256, 512], xlabel="Present clips")
    closed.spines["left"].set_visible(False)
    ax.set_title("(b) Decisions after rejection", weight="bold", fontsize=9, loc="left", pad=11)
    ax.set_ylabel("Correct titles / 512 present", fontsize=8)
    ax.grid(axis="y", color="#E1E5E7", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.set(
        ylim=(156, 520),
        yticks=[200, 300, 400, 500],
        xlim=(0, 52),
        xticks=[0, 10, 20, 30, 40, 50],
        xlabel="False accepts / 512 absent",
    )
    methods = [
        ("cosine", "LSH cosine", TEAL, "D", "--", -12),
        ("fusion", "Cosine + landmarks", FUSION, "s", "-", 8),
    ]
    for key, name, color, marker, style, text_offset in methods:
        rows = sorted(
            (r for r in study["runs"] if r["method"] == key and r["target"] is not None), key=lambda r: r["target"]
        )
        assert [r["target"] for r in rows] == [0.0025, 0.01, 0.02, 0.05, 0.1]
        assert all(r["test"]["known"] == r["test"]["unknown"] == 512 for r in rows)
        xs = [r["test"]["false_accepts"] for r in rows]
        ys = [r["test"]["correct"] for r in rows]
        ax.plot(xs, ys, linestyle=style, marker=marker, markersize=5, color=color, linewidth=1.5)
        for i, (x, y) in enumerate(zip(xs, ys)):
            dx, dy, align = 0, text_offset, "center"
            if i == 0 and key == "fusion":
                dx, dy, align = 7, 1, "left"
            elif key == "cosine" and i == 1:
                dx, dy, align = 6, -8, "left"
            elif key == "cosine" and i == 2:
                dx, dy, align = 6, -3, "left"
            elif i == 0:
                dx, dy, align = 6, -7, "left"
            ax.annotate(
                str(y),
                (x, y),
                xytext=(dx, dy),
                textcoords="offset points",
                color=color,
                fontsize=8,
                ha=align,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.3},
            )
    handles = [
        plt.Line2D([], [], color=color, marker=marker, ls=style, ms=4, label=name)
        for _, name, color, marker, style, _ in methods
    ]
    ax.legend(handles=handles, frameon=False, loc="lower right", fontsize=7.4, handlelength=1.1, borderaxespad=0.12)
    fig.text(
        0.025,
        0.025,
        "Each marker is one fitted rule. From left to right, the development false-accept targets are 0.25%, 1%, 2%, 5% and 10%.",
        fontsize=7.25,
    )
    save(fig, "landmark-operating-points.pdf")


def read_csv(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def acoustic_figure():
    misses = read_csv("acoustic-original-misses.csv")
    timings = read_csv("acoustic-latency.csv")
    assert len({r["query"] for r in misses}) == 22
    assert len({r["group_id"] for r in misses}) == 21
    assert len({r["query"] for r in timings}) == 64
    fig = plt.figure(figsize=(7.1, 3.55))
    layout = fig.add_gridspec(
        2, 2, left=0.04, right=0.975, top=0.88, bottom=0.12, hspace=0.70, wspace=0.35, height_ratios=[1, 1.13]
    )
    full = fig.add_subplot(layout[0, :])
    left = fig.add_subplot(layout[1, 0])
    right = fig.add_subplot(layout[1, 1])
    summary = json.loads((HERE / "acoustic-results.json").read_text())["methods"]
    values = []
    series = [
        ("lsh5", "LSH 5", TEAL, "D"),
        ("lsh10", "LSH 10", "#926814", "^"),
        ("dual", "LSH + acoustic", FUSION, "s"),
    ]
    for method, name, color, marker in series:
        group = summary[method]
        forced = group["closed"]["test"]
        values.append([forced["pool"], forced["top1"], group["0.01"]["test"]["correct"]])
    for i, stage in enumerate(["Source in pool", "Source ranked first", "Correct title accepted"]):
        for j, (_, name, color, marker) in enumerate(series):
            y = 0.73 - j * 0.33
            x = i * 1.17
            full.plot(x, y, marker=marker, ms=4.5, color=color)
            full.text(x + 0.06, y, name, va="center", fontsize=7.7)
            full.text(
                x + 0.93, y, f"{values[j][i]} / 512", ha="right", va="center", color=color, fontsize=8.2, weight="bold"
            )
        full.text(i * 1.17, 1.04, stage, fontsize=8.5, weight="bold")
    full.set(xlim=(-0.06, 3.32), ylim=(-0.08, 1.16))
    full.axis("off")
    full.set_title("(a) Held-out recognition", loc="left", fontweight="bold", fontsize=9, pad=10)
    left.set_title("(b) Recovery of 22 LSH misses", loc="left", fontweight="bold", fontsize=9, pad=11)
    left.set(xlim=(-6.9, 12.2), ylim=(3.53, -0.53))
    left.axis("off")
    cases = [
        ("speed_up+voice_over+compression", "Combined"),
        ("speed_up", "Speed-up"),
        ("voice_over", "Voice-over"),
        ("noise", "Noise"),
    ]
    styles = [("s", TEAL, TEAL, "Accepted"), ("^", "white", PURPLE, "Found only"), ("x", ORANGE, ORANGE, "Missed")]
    totals = np.zeros(3, dtype=int)
    for row, (case, label) in enumerate(cases):
        samples = [r for r in misses if r["distortion"] == case]
        ranked = sum(int(r["dual_rank"]) > 0 for r in samples)
        accepted = sum(r["dual_correct_accepted"] == "True" for r in samples)
        assert all(r["dual_correct_accepted"] != "True" or int(r["dual_rank"]) == 1 for r in samples)
        counts = np.array([accepted, ranked - accepted, len(samples) - ranked])
        totals += counts
        left.text(-6.9, row, label, va="center")
        x = 0
        for n, (marker, face, edge, _) in zip(counts, styles):
            left.plot(
                range(x, x + n),
                np.full(n, row),
                ls="none",
                marker=marker,
                markersize=5.8,
                markerfacecolor=face,
                markeredgecolor=edge,
                markeredgewidth=1.1,
            )
            x += n
    assert totals.tolist() == [9, 4, 9]
    handles = [plt.Line2D([], [], ls="none", marker=m, ms=6, mfc=f, mec=e, label=label) for m, f, e, label in styles]
    left.legend(
        handles=handles,
        loc="upper left",
        bbox_to_anchor=(-0.01, -0.06),
        frameon=False,
        handlelength=0.85,
        columnspacing=0.7,
        borderpad=0,
        fontsize=8.5,
        ncol=3,
    )

    right.set_title("(c) 64 paired GPU queries", loc="left", fontweight="bold", fontsize=9, pad=18)
    right.text(
        0,
        1.01,
        "Faint marker = one query     Vertical bar = median",
        transform=right.transAxes,
        fontsize=7.35,
        va="bottom",
    )
    right.spines[["left"]].set_visible(False)
    right.set(
        xlim=(14.6, 20.6),
        ylim=(2.65, -0.63),
        xticks=[15, 16, 17, 18, 19, 20],
        yticks=[],
        xlabel="Decoded clip to decision (ms)",
    )
    rng = np.random.default_rng(52)
    jitter = rng.uniform(-0.135, 0.135, len(timings))
    for y, (key, name, color, marker) in enumerate(series):
        values = np.array([float(r[key]) for r in timings])
        right.scatter(values, y + jitter, s=8, color=color, alpha=0.34, linewidths=0, marker=marker)
        median = np.median(values)
        right.plot([median, median], [y - 0.21, y + 0.21], color=color, linewidth=2, solid_capstyle="butt", zorder=4)
        right.text(14.68, y - 0.26, f"{name}   {median:.2f}", color=color, fontsize=8, va="bottom", fontweight="bold")
    save(fig, "acoustic-recovery.pdf")


if __name__ == "__main__":
    landmark_figure()
    acoustic_figure()
