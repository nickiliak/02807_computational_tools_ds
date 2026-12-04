"""Regenerate the five report charts from the adjacent, checked measurements."""

import json
from pathlib import Path


import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

if __name__ == "__main__":
    plt.switch_backend("Agg")

HERE = Path(__file__).resolve().parent
APP = HERE.parent.parent
D = json.loads((HERE / "measurements.json").read_text(encoding="utf-8"))
EXACT, ACC, FAST, IVF, CPU = "#1764AA", "#00866B", "#DC6818", "#7546AE", "#A53073"
GRAY = "#737A80"
style = {
    "exact": (EXACT, "o"),
    "lsh": (ACC, "D"),
    "speed": (FAST, "^"),
    "ivf": (IVF, "s"),
    "cpu": (CPU, "h"),
}
method_names = {
    "exact": "Exact cosine",
    "lsh": "Accuracy-first LSH",
    "speed": "Speed-first LSH",
    "ivf": "IVF",
    "cpu": "Small CPU LSH",
}
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 8.3,
        "axes.labelsize": 8.1,
        "axes.titlesize": 9.2,
        "xtick.labelsize": 7.8,
        "ytick.labelsize": 7.8,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#788087",
        "axes.linewidth": 0.6,
        "xtick.major.size": 2.5,
        "ytick.major.size": 2.5,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "axes.axisbelow": True,
        "lines.solid_capstyle": "butt",
        "lines.dash_capstyle": "butt",
        "grid.color": "#DCE1E3",
        "grid.linewidth": 0.55,
        "pdf.fonttype": 42,
        "savefig.facecolor": "white",
        "legend.frameon": False,
        "legend.fontsize": 7.7,
    }
)


def key(method, label=None):
    color, mark = style[method]
    return Line2D(
        [],
        [],
        label=label or method_names[method],
        color=color,
        marker=mark,
        lw=0,
        ms=5,
    )


def point(ax, x, y, method, **kwargs):
    color, mark = style[method]
    ax.scatter(
        x,
        y,
        marker=mark,
        color=color,
        s=24,
        linewidth=0.35,
        edgecolor="white",
        zorder=4,
        **kwargs,
    )


def save(fig, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        path,
        metadata={
            "CreationDate": None,
            "ModDate": None,
            "Title": path.stem.replace("-", " ").title(),
        },
    )
    plt.close(fig)


def build_lsh_design():
    fig = plt.figure(figsize=(7, 2.88))
    a = fig.add_axes([0.075, 0.175, 0.325, 0.555])
    x = np.linspace(0.3, 1, 400)

    def cosine(v, bits, tables):
        return 1 - (1 - (1 - np.arccos(v) / np.pi) ** bits) ** tables

    med = D["medians"]["speed_up+voice_over+compression"]["median_cos"]
    for method, bits, tables, dash, dy in [
        ("lsh", 10, 64, "-", -0.10),
        ("speed", 14, 32, "--", -0.09),
    ]:
        c = style[method][0]
        a.plot(x, cosine(x, bits, tables), color=c, ls=dash, lw=1.5)
        y = cosine(med, bits, tables)
        a.text(med + 0.008, y + dy, f"{y:.2f}", fontsize=7.6, color=c)
    for name, label, y in [
        ("speed_up+voice_over+compression", "All three", 1.01),
        ("speed_up", "Speed", 1.01),
        ("voice_over", "Voice", 1.10),
        ("compression", "MP3", 1.01),
    ]:
        m = D["medians"][name]["median_cos"]
        a.axvline(m, color="#899298", ls=(0, (2, 2)), lw=0.65, zorder=0)
        a.text(
            m,
            y,
            label,
            ha="center",
            va="bottom",
            fontsize=7,
            transform=a.get_xaxis_transform(),
        )
    a.legend(
        handles=[
            Line2D([], [], color=ACC, lw=1.5, label="10 bits × 64 tables"),
            Line2D([], [], color=FAST, lw=1.5, ls="--", label="14 bits × 32 tables"),
            Line2D([], [], color="#697279", lw=0.8, ls=(0, (2, 2)), label="Median source cosine"),
        ],
        loc="upper left",
        bbox_to_anchor=(-0.12, 1.37),
        handlelength=1.8,
        handletextpad=0.3,
        borderpad=0.12,
        labelspacing=0.25,
    )
    a.set(
        xlim=(0.30, 1),
        ylim=(0, 1.015),
        xticks=[0.3, 0.5, 0.7, 0.9, 1],
        yticks=[0, 0.25, 0.5, 0.75, 1],
        xlabel="Cosine to the song’s best window",
        ylabel="Inclusion probability",
    )
    a.grid(axis="y")
    exact = 100 * D["gpu_dev_exact"]
    marks = {0: "o", 1: "s", 3: "^"}
    b = fig.add_axes([0.505, 0.175, 0.483, 0.54])
    b.set(
        xscale="log",
        xlim=(0.25, 48),
        ylim=(91.55, 98.65),
        yticks=[92, 94, 96, 98],
        ylabel="Correct track (%)",
        xlabel="Window visits per query (% of catalogue, including repeats)",
    )
    b.set_xticks([0.3, 1, 3, 10, 30], ["0.3", "1", "3", "10", "30"])
    b.tick_params(axis="x", which="minor", length=0)
    b.grid(axis="y")
    b.axhline(exact, ls=(0, (4, 2)), color=EXACT, lw=0.9)
    families = []
    for bits, tables, color, dash, label in [
        (10, 32, "#AA326D", "-.", "10 × 32 (open)"),
        (12, 24, "#6544AE", ":", "12 × 24"),
        (10, 64, ACC, "-", "10 × 64 · ▲ accuracy-first"),
        (14, 32, FAST, "--", "14 × 32 · ▲ speed-first"),
    ]:
        rows = sorted(
            (r for r in D["gpu_grid"] if (r["bits"], r["tables"]) == (bits, tables)),
            key=lambda r: r["probes"],
        )
        xx = [100 * r["catalogue_visit_fraction"] for r in rows]
        yy = [100 * r["dev_accuracy"] for r in rows]
        b.plot(xx, yy, ls=dash, lw=1.35, color=color, zorder=2)
        families.append(Line2D([], [], color=color, ls=dash, lw=1.5, label=label))
        # The 10-bit families almost coincide at 8% and 16% of catalogue size.
        # Open symbols around smaller filled symbols show both true coordinates.
        open_marker = (bits, tables) == (10, 32)
        for r, px, py in zip(rows, xx, yy):
            probes = r["probes"]
            size = 5.2
            if open_marker:
                size = 10.5 if probes == 3 else 8.5
            elif (bits, tables) == (10, 64) and probes < 3:
                size = 3.5
            b.plot(
                px,
                py,
                marker=marks[probes],
                ms=size,
                mfc="white" if open_marker else color,
                mec=color if open_marker else "white",
                mew=1.15 if open_marker else 0.5,
                zorder=3 if open_marker else 4,
            )
    fig.legend(
        handles=families,
        ncol=2,
        loc="upper left",
        bbox_to_anchor=(0.503, 0.906),
        borderaxespad=0,
        borderpad=0,
        handlelength=2.2,
        handletextpad=0.4,
        columnspacing=1.2,
        labelspacing=0.25,
    )
    handles = [
        Line2D(
            [],
            [],
            marker=mark,
            ls="none",
            color="#3D4750",
            ms=4.8,
            label="0 extra probes" if probes == 0 else f"{probes} extra",
        )
        for probes, mark in marks.items()
    ]
    handles.append(Line2D([], [], color=EXACT, ls=(0, (4, 2)), lw=0.85, label=f"Exact {exact:.2f}%"))
    fig.legend(
        handles=handles,
        ncol=4,
        loc="center left",
        bbox_to_anchor=(0.503, 0.758),
        borderaxespad=0,
        borderpad=0,
        handlelength=1.2,
        handletextpad=0.22,
        columnspacing=0.65,
    )
    fig.text(
        0.03,
        0.965,
        "(a) Can a distorted clip reach its own song?",
        fontweight="bold",
        fontsize=8.9,
        va="top",
    )
    fig.text(
        0.503,
        0.965,
        "(b) Bits × tables on 2,542 development clips",
        fontweight="bold",
        fontsize=8.9,
        va="top",
    )
    return fig


def lsh_design():
    fig = build_lsh_design()
    save(fig, APP / "figures/lsh-design.pdf")


def build_catalogue():
    fig, (timing, accuracy) = plt.subplots(1, 2, figsize=(7, 2.96))
    fig.subplots_adjust(left=0.075, right=0.984, bottom=0.20, top=0.80, wspace=0.31)
    cats = D["catalogues"]
    methods = ["exact", "lsh", "ivf"]
    for ax in (timing, accuracy):
        ax.grid(axis="y")
        ax.set_xticks([0, 1], ["Medium", "Large"])
    timing.set_title("(a) GPU lookup")
    timing.set(ylabel="Lookup time (ms)", xlim=(-0.13, 1.65), ylim=(0, 0.75), yticks=[0, 0.2, 0.4, 0.6])
    accuracy.set_title("(b) Identification accuracy")
    accuracy.set(ylabel="Correct track (%)", xlim=(-0.13, 1.13), ylim=(87.5, 100), yticks=[88, 90, 92, 94, 96, 98, 100])
    for method, dx in zip(methods, [-0.038, 0.038, 0]):
        color, marker = style[method]
        xx = np.array([0, 1]) + dx
        rows = [cats[size]["timing"][method] for size in ("medium", "large")]
        med = np.array([r["median_ms"] for r in rows])
        p95 = np.array([r["p95_ms"] for r in rows])
        timing.vlines(xx, med, p95, color=color, lw=1.0)
        timing.plot(xx, p95, ls="none", marker="_", ms=6.0, mew=1.0, color=color)
        timing.plot(xx, med, color=color, lw=1.6, marker=marker, ms=5.8, mec="white", mew=0.45)
        timing.text(1.11, med[1], f"{med[1]:.3f} / {p95[1]:.3f}", color=color, fontsize=7.6, va="center")
        for group, ls in [("standard", "-"), ("tiktok", "--")]:
            selected = [cats[size]["methods"][group][method] for size in ("medium", "large")]
            yy = [100 * r["correct"] / r["queries"] for r in selected]
            accuracy.plot(xx, yy, color=color, ls=ls, lw=1.4, marker=marker, ms=5.8, mec="white", mew=0.45)
    timing.text(1.11, 0.72, "Median / p95", fontsize=7.3, va="top", fontweight="bold")
    # Draw a one-sided whisker in a labeled key, with the cap only at the upper end.
    sample = timing.inset_axes([0.035, 0.72, 0.245, 0.25])
    sample.set(xlim=(0, 1), ylim=(0, 1), xticks=[], yticks=[], facecolor="#F8FAFB")
    for spine in sample.spines.values():
        spine.set(visible=True, color="#C9D2D7", linewidth=0.55)
    sample.plot([0.12, 0.12], [0.24, 0.75], lw=1.1, color="#36454F")
    sample.plot(0.12, 0.75, ls="none", marker="_", ms=7, color="#36454F")
    sample.plot(0.12, 0.24, ls="none", marker="o", ms=4.8, color="#36454F")
    sample.text(0.26, 0.75, "p95", va="center", fontsize=7.5)
    sample.text(0.26, 0.24, "Median", va="center", fontsize=7.5)
    group_handles = []
    for group, label, ls in [("standard", "Standard", "-"), ("tiktok", "TikTok-like", "--")]:
        n = cats["medium"]["methods"][group]["exact"]["queries"]
        group_handles.append(Line2D([], [], color="#36454F", ls=ls, lw=1.35, label=f"{label} ({n:,})"))
    accuracy.legend(
        handles=group_handles,
        loc="lower left",
        fontsize=7.3,
        handlelength=2.1,
        handletextpad=0.5,
        labelspacing=0.3,
        borderpad=0.1,
    )
    fig.legend(
        handles=[key(m) for m in methods],
        loc="upper center",
        ncol=3,
        handletextpad=0.2,
        columnspacing=1.8,
        bbox_to_anchor=(0.50, 1.0),
    )
    fig.text(
        0.52,
        0.043,
        "     •     ".join(
            f"{size.title()}   {c['tracks']:,} tracks · {c['windows']:,} windows" for size, c in cats.items()
        ),
        ha="center",
        fontsize=7.8,
    )
    return fig


def catalogue():
    fig = build_catalogue()
    path = APP / "figures/catalogue-growth.pdf"
    save(fig, path)


def distortion():
    fig = plt.figure(figsize=(6.54, 3.54))
    a = fig.add_axes([0.245, 0.145, 0.43, 0.715])
    table = fig.add_axes([0.685, 0.145, 0.304, 0.715], sharey=a)
    names = {
        "compression": "MP3 compression",
        "voice_over": "Voice-over",
        "speed_up": "Speed-up",
        "speed_up+voice_over+compression": "All three combined",
        "time_stretch+pitch_shift": "Time stretch + pitch",
        "reverb+noise": "Reverb + noise",
    }
    order = [
        "low_pass",
        "high_pass",
        "pitch_shift",
        "echo",
        "time_stretch",
        "reverb",
        "band_pass",
        "time_stretch+pitch_shift",
        "noise",
        "reverb+noise",
        "compression",
        "voice_over",
        "speed_up",
        "speed_up+voice_over+compression",
    ]
    rows = {r["family"]: r for r in D["distortions"]}
    ticks = []
    labels = []
    for i, family in enumerate(order):
        row = rows[family]
        y = i + (1.33 if i >= 10 else 0)
        ticks.append(y)
        labels.append(names.get(family, family.replace("_", " ").capitalize()))
        vals = {k: 100 * row[k] / row["n"] for k in ("exact", "accuracy", "speed")}
        a.plot(
            [vals["speed"], vals["exact"], vals["accuracy"]], [y, y - 0.23, y + 0.23], color="#808B94", lw=0.8, zorder=1
        )
        for method, k, dy in [
            ("exact", "exact", -0.23),
            ("lsh", "accuracy", 0.23),
            ("speed", "speed", 0),
        ]:
            point(a, vals[k], y + dy, method)
        for x, k in zip([0.104, 0.36, 0.63], ["exact", "accuracy", "speed"]):
            table.text(
                x,
                y,
                f"{vals[k]:.1f}",
                ha="center",
                va="center",
                fontsize=7.5,
                color={"exact": EXACT, "accuracy": ACC, "speed": FAST}[k],
            )
        table.text(0.985, y, f"{row['n']:,}", ha="right", va="center", fontsize=7.5)
    for y, name in [(-1.15, "Standard effects"), (10.24, "TikTok-like effects")]:
        a.text(
            -0.54,
            y,
            name,
            fontweight="bold",
            fontsize=8,
            transform=a.get_yaxis_transform(),
            va="center",
        )
    for x, label, k in zip(
        [0.104, 0.36, 0.63, 0.985],
        ["Exact", "Acc.", "Speed", "Clips"],
        ["exact", "lsh", "speed", None],
    ):
        table.text(
            x,
            -1.15,
            label,
            ha="center" if k else "right",
            va="center",
            fontweight="bold",
            fontsize=7.6,
            color=style[k][0] if k else "#252C32",
        )
    a.set(
        yticks=ticks,
        yticklabels=labels,
        ylim=(15.05, -1.65),
        xlim=(64, 100.3),
        xticks=[65, 70, 75, 80, 85, 90, 95, 100],
        xlabel="Correct track (%)",
    )
    a.tick_params(axis="y", length=0)
    a.spines["left"].set_visible(False)
    a.grid(axis="x")
    table.set_axis_off()
    fig.legend(
        handles=[key(k) for k in ("exact", "lsh", "speed")]
        + [Line2D([], [], color="#808B94", lw=0.8, label="Same effect")],
        loc="upper center",
        ncol=4,
        handletextpad=0.25,
        columnspacing=1.4,
        bbox_to_anchor=(0.5, 1.0),
    )
    save(fig, APP / "figures/medium-distortions.pdf")


def cpu_sweep():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.54, 2.53), gridspec_kw={"width_ratios": [1.25, 1]})
    fig.subplots_adjust(left=0.08, right=0.986, bottom=0.19, top=0.81, wspace=0.58)
    a.set_title("(a) Development (507 clips)")
    b.set_title("(b) Held-out identification")
    a.set(
        xscale="log",
        xlim=(0.022, 2.4),
        ylim=(69, 101),
        xlabel="Median CPU lookup (ms)",
        ylabel="Correct track (%)",
    )
    a.set_xticks([0.03, 0.1, 0.3, 1], ["0.03", "0.1", "0.3", "1"])
    a.tick_params(axis="x", which="minor", length=0)
    a.grid(axis="y")
    a.axhline(100 * D["cpu_exact_hits"] / 507, ls="--", color=EXACT, lw=0.85)
    a.text(0.027, 98.75, "Exact cosine (98.0%)", color=EXACT, fontsize=7.3)
    bit_styles = [
        (8, "#137A73", ":", "v"),
        (10, CPU, "-", "h"),
        (12, "#A45215", "--", "^"),
    ]
    for bits, shade, ls, mark in bit_styles:
        rows = [r for r in D["cpu_grid"] if r["bits"] == bits]
        x = [r["median_ms"] for r in rows]
        y = [100 * r["correct"] / D["cpu_dev_n"] for r in rows]
        a.plot(x, y, color=shade, marker=mark, ms=4.9, mec="white", mew=0.3, ls=ls, lw=1.25)
        for row, px, py in zip(rows, x, y):
            if row["bits"] == 10 and row["tables"] == 32:
                a.scatter(px, py, s=78, facecolors="none", edgecolor=CPU, lw=0.95)
    handles = [Line2D([], [], color=c, ls=ls, marker=m, ms=4, label=f"{bits} bits") for bits, c, ls, m in bit_styles]
    handles.append(Line2D([], [], ls="none", marker="o", mfc="none", mec=CPU, ms=7.3, label="Selected"))
    a.legend(
        handles=handles,
        title="8 → 16 → 32 tables",
        title_fontsize=7.2,
        loc="lower right",
        handlelength=1.4,
        handletextpad=0.35,
        labelspacing=0.22,
    )
    group = list(D["cpu_test"])
    for i, name in enumerate(group):
        row = D["cpu_test"][name]
        exact, cpu = [100 * row[k] / row["n"] for k in ("exact", "cpu_lsh")]
        b.plot([cpu, exact], [i, i], color="#808B94", lw=0.8, zorder=1)
        for x, m, dx in [(cpu, "cpu", -4), (exact, "exact", 4)]:
            point(b, x, i, m)
            b.annotate(
                f"{x:.1f}",
                (x, i),
                xytext=(
                    dx,
                    5 if m == "exact" and i == 0 else -6 if m == "cpu" and i == 0 else 0,
                ),
                textcoords="offset points",
                va="center",
                ha="right" if dx < 0 else "left",
                color=style[m][0],
                fontsize=7.8,
            )
    b.set(
        yticks=range(3),
        yticklabels=group,
        ylim=(2.65, -0.65),
        xlim=(48, 106.5),
        xticks=[50, 60, 70, 80, 90, 100],
        xlabel="Correct track (%)",
    )
    b.spines["left"].set_visible(False)
    b.tick_params(axis="y", length=0)
    b.grid(axis="x")
    fig.legend(
        handles=[
            key("exact"),
            key("cpu", "Selected CPU LSH (10 bits × 32 tables)"),
            Line2D([], [], color="#808B94", lw=0.8, label="Same held-out set"),
        ],
        loc="upper center",
        ncol=3,
        handletextpad=0.2,
        bbox_to_anchor=(0.5, 1.015),
    )
    save(fig, APP / "figures/small-cpu-sweep.pdf")


def ivf_plot():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.54, 2.6), gridspec_kw={"width_ratios": [0.91, 1.14]})
    fig.subplots_adjust(left=0.12, right=0.99, top=0.80, bottom=0.26, wspace=0.51)
    a.set_title("(a) Held-out identification")
    b.set_title("(b) Development (2,542 clips)")
    mappings = {"Exact": "exact", "Frozen LSH": "lsh", "IVF": "ivf"}
    for r in D["ivf_test"]:
        m = mappings[r["method"]]
        col = style[m][0]
        y = {"Standard": 0, "TikTok-like": 1}[r["query_set"]] + {
            "exact": -0.17,
            "lsh": 0,
            "ivf": 0.17,
        }[m]
        x = r["track_accuracy"] * 100
        point(a, x, y, m)
        a.annotate(
            f"{x:.1f}",
            (x, y),
            xytext=(5, 0),
            textcoords="offset points",
            va="center",
            color=col,
            fontsize=7.3,
        )
    a.set(
        yticks=[0, 1],
        yticklabels=["Standard", "TikTok-like"],
        ylim=(1.42, -0.45),
        xlim=(92, 100),
        xlabel="Correct track (%)",
    )
    a.grid(axis="x")
    a.tick_params(axis="y", length=0)
    a.spines["left"].set_visible(False)
    b.grid(axis="y")
    b.set(
        xlabel="Median GPU lookup (ms)",
        ylabel="Correct track (%)",
        ylim=(72, 100.2),
        xlim=(0.058, 0.151),
    )
    baselines = []
    for delta, ls, name in [(0, "--", "Exact"), (-0.5, ":", "0.5 points below exact")]:
        level = D["gpu_dev_exact"] * 100 + delta
        b.axhline(level, color=EXACT, lw=0.95, ls=ls)
        baselines.append(Line2D([], [], color=EXACT, lw=0.95, ls=ls, label=f"{name} ({level:.2f}%)"))
    marks = {1: "o", 4: "s", 16: "^"}
    cluster_handles = []
    for clusters, ls, color in [(64, "-.", "#35828A"), (256, "-", IVF), (1024, "--", "#B15629")]:
        rows = sorted(
            (r for r in D["ivf_grid"] if r["clusters"] == clusters),
            key=lambda r: r["probes"],
        )
        x = [r["dev_ivf_median_ms"] for r in rows]
        y = [r["dev_accuracy"] * 100 for r in rows]
        b.plot(x, y, ls=ls, lw=1.35, color=color, zorder=2)
        cluster_handles.append(Line2D([], [], color=color, ls=ls, lw=1.35, label=f"{clusters:,} clusters"))
        for r, px, py in zip(rows, x, y):
            b.plot(px, py, ls="none", marker=marks[r["probes"]], ms=5.0, color=color, mec="white", mew=0.35, zorder=3)
        if clusters == 256:
            b.scatter(x[-1], y[-1], s=86, facecolors="none", edgecolor=IVF, lw=0.95, zorder=5)
    b.legend(
        handles=cluster_handles,
        loc="center",
        bbox_to_anchor=(0.46, 0.39),
        fontsize=7.4,
        frameon=True,
        facecolor="white",
        framealpha=1,
        edgecolor="none",
        handlelength=2.2,
        handletextpad=0.45,
        borderaxespad=0,
        borderpad=0.25,
        labelspacing=0.23,
    )
    fig.legend(
        handles=[key(k) for k in ("exact", "lsh", "ivf")],
        ncol=3,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.015),
        handletextpad=0.18,
    )
    probe_handles = [
        Line2D(
            [],
            [],
            ls="none",
            color="#3D4750",
            marker=m,
            ms=4.7,
            label=f"Probe {n} list" if n == 1 else f"Probe {n} lists",
        )
        for n, m in marks.items()
    ]
    probe_handles.append(Line2D([], [], ls="none", marker="o", ms=7.3, mec=IVF, mfc="none", label="Selected IVF"))
    fig.legend(
        handles=probe_handles,
        ncol=4,
        loc="center",
        bbox_to_anchor=(0.5, 0.089),
        fontsize=7.5,
        borderpad=0,
        handlelength=1.2,
        handletextpad=0.3,
        columnspacing=1.3,
    )
    fig.legend(
        handles=baselines,
        ncol=2,
        loc="center",
        bbox_to_anchor=(0.5, 0.028),
        fontsize=7.5,
        borderpad=0,
        handlelength=2.5,
        handletextpad=0.4,
        columnspacing=1.6,
    )
    save(fig, APP / "figures/ivf-medium.pdf")


if __name__ == "__main__":
    lsh_design()
    catalogue()
    distortion()
    cpu_sweep()
    ivf_plot()
