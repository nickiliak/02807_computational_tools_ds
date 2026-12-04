"""Redraw three result exhibits from the CSV and JSON files in this directory."""
import csv
import json
from pathlib import Path


import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

if __name__ == "__main__":
    plt.switch_backend("Agg")

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent.parent / "figures"
INK, TEAL, ORANGE, PURPLE, BLUE = "#36454F", "#00866B", "#DC6818", "#7546AE", "#1764AA"
GRID = "#DCE3E5"
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "pdf.fonttype": 42,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
    }
)


def read_csv(name):
    with (HERE / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def grid(ax, horizontal=False):
    ax.set_axisbelow(True)
    ax.grid(axis="y" if horizontal else "x", color=GRID, linewidth=0.7)
    ax.tick_params(length=0, pad=4)


def finish(fig, filename):
    fig.savefig(FIGURES / filename, bbox_inches="tight", pad_inches=0.055, metadata={"CreationDate": None})
    plt.close(fig)


def build_projection():
    rows = {(r["family"], r["effect"]): r for r in read_csv("projection-by-effect.csv")}
    panels = [
        (
            "queries",
            "Standard",
            [
                ("all", "All standard"),
                ("band_pass", "Band-pass"),
                ("echo", "Echo"),
                ("high_pass", "High-pass"),
                ("low_pass", "Low-pass"),
                ("noise", "Noise"),
                ("pitch_shift", "Pitch shift"),
                ("reverb", "Reverb"),
                ("reverb+noise", "Reverb + noise"),
                ("time_stretch", "Time stretch"),
                ("time_stretch+pitch_shift", "Stretch + pitch"),
            ],
        ),
        (
            "queries_tiktok",
            "TikTok-like",
            [
                ("all", "All TikTok-like"),
                ("compression", "MP3"),
                ("speed_up", "Speed-up"),
                ("voice_over", "Speech"),
                ("speed_up+voice_over+compression", "Speed + speech + MP3"),
            ],
        ),
    ]
    fig = plt.figure(figsize=(7.1, 2.67))
    for i, (family, title, effects) in enumerate(panels):
        # Both panels print exact percentages and use the same zero-to-100 scale.
        x0 = 0.005 + i * 0.51
        fx = [x0, x0 + 0.183, x0 + 0.339, x0 + 0.402, x0 + 0.478]
        fig.text(x0, 0.955, f"({chr(97+i)}) {title}", fontsize=9, weight="bold")
        fig.text(fx[1], 0.858, "0", ha="left", fontsize=7.1, color=INK)
        fig.text(fx[1] + 0.099, 0.858, "100%", ha="right", fontsize=7.1, color=INK)
        for x, label in zip(fx[2:], ["Raw\n(%)", "Head\n(%)", "Clips"]):
            fig.text(x, 0.858, label, fontsize=7.6, ha="right", weight="bold")
        for edge in [fx[1], fx[1] + 0.099]:
            fig.add_artist(
                Line2D(
                    [edge, edge],
                    [0.775 - (len(effects) - 1) * 0.069 - 0.024, 0.808],
                    transform=fig.transFigure,
                    lw=0.4,
                    color=GRID,
                    zorder=0.5,
                )
            )
        for j, (effect, label) in enumerate(effects):
            row = rows[family, effect]
            n = int(row["clips"])
            raw, head = [100 * int(row[k]) / n for k in ("raw_correct", "trained_correct")]
            y = 0.775 - j * 0.069
            fig.text(fx[0], y, label, va="center", fontsize=7.5, weight="bold" if j == 0 else "normal")
            if family == "queries_tiktok" and effect == "speed_up+voice_over+compression":
                # Keep the long row name clear of the graph.
                fig.texts[-1].set_text("All three effects")

            def axis_x(score, origin=fx[1]):
                return origin + 0.099 * score / 100

            fig.add_artist(
                Line2D(
                    [axis_x(raw), axis_x(head)],
                    [y, y],
                    transform=fig.transFigure,
                    color="#7895ab",
                    lw=1.3,
                    solid_capstyle="butt",
                    zorder=2,
                )
            )
            for value, marker, face, edge in [(head, "D", BLUE, BLUE), (raw, "o", "white", INK)]:
                fig.add_artist(
                    Line2D(
                        [axis_x(value)],
                        [y],
                        transform=fig.transFigure,
                        ls="none",
                        marker=marker,
                        ms=3.0,
                        mec=edge,
                        mfc=face,
                        mew=0.7,
                        zorder=3,
                    )
                )
            for x, value in zip(fx[2:], [f"{raw:.1f}", f"{head:.1f}", f"{n:,}"]):
                fig.text(x, y, value, ha="right", va="center", fontsize=7.5)
            if j == 0:
                fig.add_artist(
                    Line2D([x0, fx[-1]], [y - 0.035, y - 0.035], transform=fig.transFigure, lw=0.6, color=GRID)
                )
    fig.legend(
        handles=[
            Line2D([], [], marker="o", mfc="white", mec=INK, ls="none", label="Raw MuQ"),
            Line2D([], [], marker="D", color=BLUE, ls="none", label="Trained head"),
        ],
        loc="center",
        bbox_to_anchor=(0.72, 0.34),
        frameon=False,
        ncol=2,
        fontsize=7.7,
        handlelength=1,
        columnspacing=1.1,
    )
    fig.text(0.515, 0.255, "The segment joins the two accuracies for each row.", fontsize=7.6)
    fig.text(0.515, 0.17, "Paired changes on TikTok-like clips", fontsize=8, weight="bold")
    total = rows["queries_tiktok", "all"]
    fig.text(0.515, 0.085, f"{int(total['gained']):,} gained", color=TEAL, fontsize=8.5)
    fig.text(0.695, 0.085, f"{int(total['lost']):,} lost", color=ORANGE, fontsize=8.5)
    return fig


def projection():
    fig = build_projection()
    finish(fig, "projection-gain.pdf")


def medium():
    d = json.loads((HERE / "medium-operating-points.json").read_text())
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.15, 2.28), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.13, right=0.975, bottom=0.20, top=0.82, wspace=0.66)
    for y, row in enumerate(d["counts"][::-1]):
        values = [
            100 * row[k] / row["queries"] for k in ["exact_correct", "primary_lsh_correct", "accuracy_first_correct"]
        ]
        for j, (value, mark, c) in enumerate(zip(values, ["o", "^", "D"], [BLUE, ORANGE, TEAL])):
            dy = (1 - j) * 0.23
            ax.scatter(value, y + dy, s=37, marker=mark, color=c, zorder=3)
            ax.annotate(
                f"{value:.2f}", (value, y + dy), xytext=(5, 0), textcoords="offset points", va="center", fontsize=8
            )
    ax.set(
        yticks=[0, 1],
        yticklabels=["TikTok-like", "Standard"],
        xlim=(88, 101.1),
        xticks=[90, 95, 100],
        ylim=(-0.54, 1.58),
        xlabel="Correct title (%)",
        title="(a) Held-out accuracy",
    )
    timing = [
        ("Speed-first", d["timing_speed"]["exact"], d["timing_speed"]["selected_lsh"], ORANGE, "^"),
        ("Accuracy-first", d["timing_accuracy"]["exact"], d["timing_accuracy"]["lsh"], TEAL, "D"),
    ]
    for y, (label, exact, lsh, color, marker) in enumerate(timing[::-1]):
        for ix, (method, data, m, c) in enumerate([("Exact", exact, "o", BLUE), ("LSH", lsh, marker, color)]):
            value = data["median_ms"]
            yy = y + (0.13 if ix == 0 else -0.13)
            bx.hlines(yy, value, data["p95_ms"], color=c, lw=1.05, zorder=2, capstyle="butt")
            bx.plot(data["p95_ms"], yy, ls="none", marker="|", ms=6, color=c, zorder=3)
            bx.scatter(value, yy, c=c, s=33, marker=m, zorder=4, edgecolors="none")
            bx.annotate(f"{value:.4f}", (value, yy), xytext=(0, 6), ha="center", textcoords="offset points", fontsize=8)
        assert exact["n"] == lsh["n"] == 256
    bx.set(
        yticks=[0, 1],
        yticklabels=["Accuracy-first", "Speed-first"],
        ylim=(-0.5, 1.6),
        xlim=(0, 0.27),
        xticks=[0, 0.1, 0.2],
        xlabel="Lookup time (ms)",
        title="(b) Paired timing blocks",
    )
    bx.text(
        0.0,
        1.005,
        "Marker = median     End cap = 95th percentile",
        transform=bx.transAxes,
        va="bottom",
        fontsize=7.2,
        color=INK,
    )
    ax.set_title("(a) Held-out accuracy", pad=15)
    bx.set_title("(b) Paired timing blocks", pad=15)
    for a in (ax, bx):
        grid(a)
    fig.legend(
        handles=[
            Line2D([], [], marker=m, ls="none", color=c, label=legend_label)
            for m, c, legend_label in [
                ("o", BLUE, "Exact"),
                ("^", ORANGE, "Speed-first LSH"),
                ("D", TEAL, "Accuracy-first LSH"),
            ]
        ],
        ncol=3,
        loc="lower center",
        bbox_to_anchor=(0.5, -0.15),
        frameon=False,
        handlelength=1,
    )
    finish(fig, "medium-operating-points.pdf")


def temporal():
    rows = read_csv("temporal-controls.csv")
    effects = [
        ("direct", "Direct audio"),
        ("room_noise", "Reverb + noise"),
        ("speed_voice_mp3", "Speed + speech + MP3"),
    ]
    assert len(rows) == 384 and len({r["track_id"] for r in rows}) == 128
    shown = [(label, [r for r in rows if r["condition"] == key]) for key, label in effects]
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.1, 2.0), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.215, right=0.98, top=0.76, bottom=0.22, wspace=0.44)
    gains = losses = 0
    for y, (label, group) in enumerate(shown[::-1]):
        assert len(group) == 128
        a = np.array([r["strongest"] == r["track_id"] for r in group])
        b = np.array([r["temporal"] == r["track_id"] for r in group])
        gain, loss = int((~a & b).sum()), int((a & ~b).sum())
        gains += gain
        losses += loss
        for offset, count, marker, color in [(+0.18, a.sum(), "o", BLUE), (-0.18, b.sum(), "D", "#B33B81")]:
            pct = 100 * count / len(group)
            left.scatter(pct, y + offset, s=24, marker=marker, color=color)
            left.annotate(
                f"{pct:.1f}",
                (pct, y + offset),
                xytext=(5, 0),
                textcoords="offset points",
                ha="left",
                va="center",
                fontsize=7.6,
                color=color,
            )
        for sign, n, color in [(1, gain, TEAL), (-1, loss, ORANGE)]:
            if n:
                right.barh(y, sign * n, height=0.44, color=color)
            right.text(sign * (n + 0.14), y, str(n), ha="left" if sign > 0 else "right", va="center", fontsize=8)
    assert (gains, losses) == (7, 5)
    left.set(
        yticks=[0, 1, 2],
        yticklabels=[p[0] for p in shown[::-1]],
        ylim=(-0.55, 2.55),
        xlim=(80, 105),
        xticks=[80, 90, 100],
        xlabel="Correct titles (%)",
    )
    right.set(
        yticks=[0, 1, 2],
        yticklabels=[],
        ylim=(-0.55, 2.55),
        xlim=(-8.0, 8.0),
        xticks=[-8, -4, 0, 4, 8],
        xticklabels=[8, 4, 0, 4, 8],
        xlabel="Paired clips",
    )
    right.axvline(0, color=INK, lw=0.7, zorder=1)
    right.text(0.22, 1.012, "Lost", color=ORANGE, transform=right.transAxes, fontsize=7.7, weight="bold", ha="center")
    right.text(0.76, 1.012, "Gained", color=TEAL, transform=right.transAxes, fontsize=7.7, weight="bold", ha="center")
    for ax, title in zip((left, right), ["(a) Accuracy by condition", "(b) Paired title changes"]):
        grid(ax)
        ax.set_title(title, fontsize=9.0, weight="bold", loc="left", pad=18)
    handles = [
        Line2D([], [], color=c, marker=m, ls="none", markersize=4, label=legend_label)
        for c, m, legend_label in [(BLUE, "o", "Strongest match"), ("#B33B81", "D", "Voting")]
    ]
    left.legend(
        handles=handles,
        ncol=2,
        frameon=False,
        loc="lower left",
        bbox_to_anchor=(0, 1.0),
        handlelength=0.65,
        columnspacing=0.8,
        borderaxespad=0,
        fontsize=7.2,
    )
    finish(fig, "temporal-voting.pdf")


if __name__ == "__main__":
    projection()
    medium()
    temporal()
