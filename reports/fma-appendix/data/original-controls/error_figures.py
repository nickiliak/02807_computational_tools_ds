"""Redraw Appendix A5 and A6; --repo refreshes the bundled measurements from Git."""
import argparse
import json
from pathlib import Path
import re
import subprocess


import matplotlib.pyplot as plt
from matplotlib.patches import Patch

plt.switch_backend("Agg")

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent.parent / "figures"
DATA = HERE / "error-counts.json"
plt.rcParams.update(
    {
        "pdf.fonttype": 42,
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#AEBAC3",
        "axes.labelcolor": "#283744",
        "text.color": "#283744",
        "xtick.color": "#45535C",
        "ytick.color": "#45535C",
    }
)


def extract(repo):
    def source(commit, path):
        return json.loads(subprocess.check_output(["git", "-C", str(repo), "show", f"{commit}:{path}"]))

    notebook = source("cd0c1be84a18f237772c6e930b54410b44b35bc5", "notebooks/report_findings.ipynb")
    output = "\n".join("".join(item.get("text", [])) for cell in notebook["cells"] for item in cell.get("outputs", []))
    rows = re.findall(
        r"(standard|tiktok): ([\d,]+) of ([\d,]+) held-out clips missed; ([\d,]+) of the misses returned a linked track",
        output,
    )
    assert len(rows) == 2
    errors = {
        name: [int(v.replace(",", "")) for v in (missed, queries, linked)] for name, missed, queries, linked in rows
    }
    medium = source("c897de3728d60c47fda5271449b8166aa09cd01b", "reports/runner-up-margin.json")["test"]
    large = source("e86ef0a1b5305d120bfc41b13f1f24448dd7a09d", "reports/large-recalibration.json")["methods"]["exact"][
        "test"
    ]
    medium = {r["rule_name"]: r for r in medium}
    decisions = []
    for row in [
        medium["maximum_score"],
        medium["score_and_margin"],
        large["frozen"]["score_and_gap"],
        large["large_development_recalibrated"]["score_and_gap"],
    ]:
        assert row["known_queries"] == row["unknown_queries"] == 1024
        decisions.append([row["known_correct_accepted"], row["unknown_false_accepts"], row["known_queries"]])
    DATA.write_text(json.dumps({"errors": errors, "decisions": decisions}, indent=2) + "\n")


def linked_figure(errors):
    fig, ax = plt.subplots(figsize=(7.1, 1.58))
    fig.subplots_adjust(left=0.15, right=0.68, top=0.75, bottom=0.35)
    for y, key in enumerate(["tiktok", "standard"]):
        missed, n, linked = errors[key]
        pct = 100 * linked / missed
        ax.barh(y, 100, color="#E2E9EC", height=0.45)
        ax.barh(y, pct, color="#1764AA", height=0.45)
        ax.text(103, y, f"{linked}/{missed} ({pct:.1f}%)", ha="left", va="center", fontsize=8)
        ax.text(152, y, f"{n:,}", ha="right", va="center", fontsize=8)
    ax.legend(
        handles=[Patch(facecolor="#1764AA", label="DBSCAN-linked"), Patch(facecolor="#E2E9EC", label="Unlinked")],
        ncol=2,
        loc="lower left",
        bbox_to_anchor=(0, 1.08),
        frameon=False,
        borderaxespad=0,
        handlelength=1,
        handletextpad=0.45,
        columnspacing=1.2,
        fontsize=8,
    )
    ax.text(103, 1.75, "Linked / wrong", ha="left", weight="bold", fontsize=8)
    ax.text(152, 1.75, "All clips", ha="right", weight="bold", fontsize=8)
    ax.set(
        yticks=[0, 1],
        yticklabels=["TikTok-like", "Standard"],
        xlim=(0, 100),
        ylim=(-0.5, 1.5),
        xticks=[0, 25, 50, 75, 100],
        xlabel="Wrong titles sharing a DBSCAN cluster with the source (%)",
    )
    ax.tick_params(length=0, pad=4)
    fig.savefig(FIGURES / "linked-errors.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def decision_figure(decisions):
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.14), sharey=True)
    fig.subplots_adjust(left=0.225, right=0.955, top=0.73, bottom=0.17, wspace=0.31)
    fig.text(0.225, 0.94, "Stems run from zero to the observed count. Labels give count and share.", fontsize=7.5)
    labels = ["Medium · score", "Medium · score + gap", "Large · Medium rule", "Large · refitted rule"]
    for column, (ax, title, color, mx, ticks) in enumerate(
        zip(
            axes,
            ["(a) Correct titles / 1,024 present", "(b) False accepts / 1,024 absent"],
            ["#00866B", "#DC6818"],
            [1100, 36],
            [[0, 250, 500, 750, 1000], [0, 10, 20, 30]],
        )
    ):
        for y, row in enumerate(decisions):
            value = row[column]
            ax.hlines(y, 0, value, lw=1.45, color=color, alpha=0.52, zorder=2, capstyle="butt")
            ax.scatter(value, y, s=25, color=color, zorder=3, edgecolors="none")
            ax.annotate(
                f"{value} ({100*value/row[2]:.2f}%)",
                (value, y),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
                fontsize=7.6,
            )
        ax.axhline(1.5, color="#D2DBDF", lw=0.8)
        ax.set(xlim=(0, mx), xticks=ticks, yticks=range(4), yticklabels=labels, ylim=(3.55, -0.55))
        ax.tick_params(length=0, pad=3)
        ax.set_title(title, fontsize=8.7, weight="bold", loc="left", pad=9)
    fig.savefig(FIGURES / "rejection-tradeoff.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path)
    cfg = parser.parse_args()
    if cfg.repo:
        extract(cfg.repo)
    data = json.loads(DATA.read_text())
    linked_figure(data["errors"])
    decision_figure(data["decisions"])
