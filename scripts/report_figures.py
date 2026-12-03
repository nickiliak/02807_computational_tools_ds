"""Report figures: LSH design evidence (Figure 1) and catalogue growth (Figure 2).

Run ``scripts/report_match_angles.py`` first, then from the repository root

    uv run python scripts/report_figures.py <release folder> <analysis folder> . reports/figures

The medians and candidate probabilities quoted in the report are written to ``figure1-stats.json`` in the analysis
folder; the copy used for the report is ``reports/report-evidence/figure1-stats.json``.
"""
import json
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

release, analysis, repo, outdir = (Path(p) for p in sys.argv[1:5])
fp = release / "data/medium/data/processed/fingerprints"

ystd = np.load(fp / "queries.npz")["track_id"]
dev_tracks = np.random.default_rng(2211).choice(np.unique(ystd), size=len(np.unique(ystd)) // 4, replace=False)
held = {}
for name in ["queries", "queries_tiktok"]:
    a = np.load(analysis / f"{name}-angles.npz")
    tid = np.load(fp / f"{name}.npz")["track_id"]
    keep = ~np.isin(tid, dev_tracks)
    held[name] = {k: a[k][keep] for k in ["true_cos", "correct", "aug"]}
    print(name, keep.sum(), "held-out; top-1", held[name]["correct"].mean())

tk = held["queries_tiktok"]
families = [
    ("compression", "MP3"),
    ("voice_over", "voice-over"),
    ("speed_up", "sped up"),
    ("speed_up+voice_over+compression", "all three"),
]


def p_candidate(cos, bits, tables):
    """Chance that a window at cosine ``cos`` shares at least one of ``tables`` keys of ``bits`` sign bits."""
    p = 1 - np.arccos(np.clip(cos, -1, 1)) / np.pi
    return 1 - (1 - p**bits) ** tables


stats = {}
for key, label in families:
    c = tk["true_cos"][tk["aug"] == key]
    c = c[np.isfinite(c)]
    med = float(np.median(c))
    stats[key] = {
        "n": int(len(c)),
        "median_cos": med,
        "p_14x32_at_median": float(p_candidate(med, 14, 32)),
        "p_10x64_at_median": float(p_candidate(med, 10, 64)),
        "mean_p_14x32": float(p_candidate(c, 14, 32).mean()),
        "mean_p_10x64": float(p_candidate(c, 10, 64).mean()),
    }
(analysis / "figure1-stats.json").write_text(json.dumps(stats, indent=1))
print(json.dumps(stats, indent=1))

ink, teal, rust, grey = "#19364a", "#008074", "#a6581a", "#8a949c"
mpl.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 7.5,
        "axes.titlesize": 8,
        "axes.labelsize": 7.5,
        "axes.edgecolor": "#4a4a4a",
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.labelsize": 7,
        "ytick.labelsize": 7,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "pdf.fonttype": 42,
    }
)

fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 2.05), layout="constrained", gridspec_kw={"width_ratios": [1.15, 1]})
x = np.linspace(0.3, 1.0, 400)
a.plot(x, p_candidate(x, 10, 64), color=teal, lw=1.8)
a.plot(x, p_candidate(x, 14, 32), color=rust, lw=1.8)
a.text(0.405, 0.80, "10 bits × 64 tables", color=teal, fontsize=7, ha="left")
a.text(0.905, 0.32, "14 bits ×\n32 tables", color=rust, fontsize=7, ha="left")
for (key, label), row in zip(families, [0, 1, 0, 0]):
    m = stats[key]["median_cos"]
    a.axvline(m, color=grey, lw=0.6, ls=(0, (2, 2)), zorder=0)
    a.text(m, 1.02 + 0.075 * row, label, ha="center", va="bottom", fontsize=6.3, color="#333333")
a.set(
    xlim=(0.3, 1.0),
    ylim=(0, 1.0),
    xlabel="Cosine between clip and its own song's best window",
    ylabel="P(candidate), no extra probes",
)
a.set_title("a  Can a distorted clip reach its own song?", pad=20)
a.spines[["right", "top"]].set_visible(False)

d = json.loads((repo / "reports/gpu-retrieval-medium.json").read_text())
sweep = d["development_sweep"]
exact_dev = 100 * d["selection"]["exact_dev_accuracy"]
xs = np.array([r["catalogue_visit_fraction"] for r in sweep]) * 100
ys = np.array([r["dev_accuracy"] for r in sweep]) * 100
b.scatter(xs, ys, s=12, color=grey, zorder=2, linewidths=0)
b.axhline(exact_dev, color=ink, lw=0.8, ls=(0, (4, 2)))
b.text(0.33, exact_dev + 0.12, "exhaustive search", color=ink, fontsize=6.5, va="bottom")
for r, color, label, dx, dy, ha in [
    (
        next(r for r in sweep if (r["bits"], r["tables"], r["probes"]) == (14, 32, 3)),
        rust,
        "14×32, 3 probes\nfastest within 0.5 pts",
        "below",
        -1.9,
        "left",
    ),
    (
        next(r for r in sweep if (r["bits"], r["tables"], r["probes"]) == (10, 64, 3)),
        teal,
        "10×64, 3 probes\nfrozen for Large",
        0,
        -1.6,
        "right",
    ),
]:
    px, py = 100 * r["catalogue_visit_fraction"], 100 * r["dev_accuracy"]
    b.scatter([px], [py], s=26, color=color, zorder=3, linewidths=0)
    tx = px * 1.05 if dx == "below" else px
    arrow = {"arrowstyle": "-", "color": color, "lw": 0.6, "shrinkA": 0, "shrinkB": 3} if dx == "below" else None
    b.annotate(label, (px, py), xytext=(tx, py + dy), color=color, fontsize=6.5, ha=ha, va="top", arrowprops=arrow)
b.set_xscale("log")
b.set_xticks([0.3, 1, 3, 10, 30], ["0.3", "1", "3", "10", "30"])
b.set(xlabel="Window visits per query (% of catalogue size)", ylabel="Development top-1 (%)", ylim=(91.5, 98.6))
b.set_title("b  Development sweep (2,542 clips)", pad=20)
b.spines[["right", "top"]].set_visible(False)
fig.savefig(outdir / "lsh-design.pdf")
fig.savefig(analysis / "lsh-design.png", dpi=200)

o = json.loads((repo / "reports/report-evidence/original-retrieval.json").read_text())
n_tk = 8992
fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 1.75), layout="constrained")
names = {"exact": "Exhaustive", "lsh": "LSH", "ivf": "IVF"}
colors = {"exact": ink, "lsh": teal, "ivf": rust}
marks = {"exact": "o", "lsh": "s", "ivf": "^"}
for m in ["exact", "lsh", "ivf"]:
    acc = [100 * o[s]["correct"]["tiktok"][m] / n_tk for s in ["medium", "large"]]
    ms = [o[s]["median_lookup_ms"][m] for s in ["medium", "large"]]
    a.plot([0, 1], acc, color=colors[m], marker=marks[m], ms=4, lw=1.6)
    b.plot([0, 1], ms, color=colors[m], marker=marks[m], ms=4, lw=1.6)
    a.text(
        1.06,
        acc[1] + {"exact": -0.12, "lsh": 0.12, "ivf": 0}[m],
        f"{names[m]} {acc[1]:.2f}",
        color=colors[m],
        fontsize=6.8,
        va="center",
    )
    b.text(1.06, ms[1], f"{names[m]} {ms[1]:.3f}", color=colors[m], fontsize=6.8, va="center")
for ax in (a, b):
    ax.set_xticks([0, 1], ["Medium\n24,970 tracks", "Large\n105,705 tracks"])
    ax.set_xlim(-0.2, 1.75)
    ax.spines[["right", "top"]].set_visible(False)
a.set(ylabel="Correct track (%)", ylim=(89, 94))
a.set_title("a  TikTok-like clips identified (8,992)")
b.set(ylabel="Median lookup (ms)", ylim=(0, 0.65))
b.set_title("b  One query on an RTX 4090")
fig.savefig(outdir / "catalogue-growth.pdf")
fig.savefig(analysis / "catalogue-growth.png", dpi=200)
