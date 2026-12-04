"""Extract and cross-check plotted values from the original committed reports and notebook."""

import argparse
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
LSH = "5e9427ee5f83cd32fdd9b5a1c8f40396c3772989"
IVF = "b35e9525385f7855b7858af046f9540c4dcb5e87"
GROWTH = "d0be3706a8b4a0b7c62e5c60b631fd3fd1abf618"
DESIGN = "cd0c1be84a18f237772c6e930b54410b44b35bc5"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("repo", type=Path)
repo = parser.parse_args().repo
sources = {}


def source(key, commit, path):
    sources[key] = {"commit": commit, "path": path}
    return json.loads(subprocess.check_output(["git", "-C", str(repo), "show", f"{commit}:{path}"]))


gpu = source("gpu", LSH, "reports/gpu-retrieval-medium.json")
ivf = source("ivf", IVF, "reports/ivf-medium.json")
growth = source("growth", GROWTH, "reports/catalogue-growth.json")
medians = source("medians", DESIGN, "reports/report-evidence/figure1-stats.json")
cpu = source("cpu", LSH, "notebooks/lsh_retrieval.ipynb")


def notebook_rows(cell, output):
    html = "".join(cpu["cells"][cell]["outputs"][output]["data"]["text/html"])
    body = html.split("<tbody>")[1].split("</tbody>")[0]
    return [re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row) for row in re.findall(r"<tr>(.*?)</tr>", body, re.DOTALL)]


def correct(n, displayed_accuracy, decimal_places=4):
    # A rounded accuracy uniquely identifies the integer hit count at these denominators.
    possible = [k for k in range(n + 1) if round(k / n, decimal_places) == displayed_accuracy]
    assert len(possible) == 1
    return possible[0]


cpu_grid = []
for _, bits, tables, accuracy, candidates, build, ms in notebook_rows(5, 1):
    cpu_grid.append(
        {
            "bits": int(bits),
            "tables": int(tables),
            "correct": correct(507, float(accuracy), 3),
            "visits": float(candidates),
            "median_ms": float(ms),
        }
    )

cpu_test = {}
for group, n, exact, lsh, *_ in notebook_rows(7, 0):
    cpu_test[group] = {
        "n": int(n),
        "exact": correct(int(n), float(exact)),
        "cpu_lsh": correct(int(n), float(lsh)),
    }
combined = next(r for r in notebook_rows(7, 1) if "speed_up+voice_over+compression" in r)
_, n, exact, lsh, *_ = combined
cpu_test["All three"] = {
    "n": int(n),
    "exact": correct(int(n), float(exact)),
    "cpu_lsh": correct(int(n), float(lsh)),
}
dev_accuracy = re.search(r"accuracy ([0-9.]+)%", "".join(cpu["cells"][5]["outputs"][0]["text"])).group(1)
cpu_exact = correct(507, round(float(dev_accuracy) / 100, 4))
assert "Development: 507 queries" in "".join(cpu["cells"][3]["outputs"][-1]["text"])
cpu_choice = min(
    (r for r in cpu_grid if r["correct"] / 507 >= cpu_exact / 507 - 0.02),
    key=lambda r: r["visits"],
)
assert (cpu_choice["bits"], cpu_choice["tables"]) == (10, 32)

assert gpu["gpu"]["device"] == ivf["gpu"]["device"] == growth["gpu"] == "NVIDIA GeForce RTX 4090"
assert gpu["split"]["dev_tracks_excluded_from_heldout"] and ivf["protocol"]["heldout_tracks_exclude_development_tracks"]
assert gpu["dataset"]["dev_queries"] == ivf["dataset"]["development_queries"] == 2542
assert gpu["dataset"]["dev_tracks"] == ivf["dataset"]["development_tracks"] == 1961
assert gpu["dataset"]["heldout_by_set"] == ivf["dataset"]["heldout_by_set"] == {"Standard": 7458, "TikTok-like": 8992}
assert (
    growth["protocol"]["medium_queries_are_identical_for_both_catalogues"]
    and growth["protocol"]["development_tracks_excluded"]
)

distortions = []
by_family = {(r["distortion"], r["method"]): r for r in ivf["heldout_by_distortion"]}
for row in gpu["heldout_by_distortion"]:
    family, n = row["distortion"], row["queries"]
    exact = round(row["exact_track_accuracy"] * n)
    fast = round(row["lsh_track_accuracy"] * n)
    accurate = by_family[family, "Frozen LSH"]
    assert accurate["queries"] == n and round(by_family[family, "Exact"]["track_accuracy"] * n) == exact
    distortions.append(
        {
            "group": row["query_set"],
            "family": family,
            "n": n,
            "exact": exact,
            "speed": fast,
            "accuracy": round(accurate["track_accuracy"] * n),
        }
    )
for row in gpu["accuracy_first_sensitivity"]["heldout"]:
    subset = [r for r in distortions if r["group"] == row["query_set"]]
    for key, source_key in [
        ("n", "queries"),
        ("exact", "exact_correct"),
        ("speed", "primary_lsh_correct"),
        ("accuracy", "accuracy_first_correct"),
    ]:
        assert sum(r[key] for r in subset) == row[source_key]

catalogues = {}
for size in ("medium", "large"):
    row = growth[size]
    catalogues[size] = {
        "tracks": row["reference_tracks"],
        "windows": row["reference_windows"],
        "methods": row["methods"],
        "timing": {
            m: {k: vals[k] for k in ("queries", "median_ms", "p95_ms")} for m, vals in row["paired_timing"].items()
        },
    }
for row in ivf["baselines"]["heldout_closed"]:
    method = {"Exact": "exact", "Frozen LSH": "lsh", "IVF": "ivf"}[row["method"]]
    group = {"Standard": "standard", "TikTok-like": "tiktok"}[row["query_set"]]
    reference = catalogues["medium"]["methods"][group][method]
    assert (row["queries"], round(row["queries"] * row["track_accuracy"])) == (
        reference["queries"],
        reference["correct"],
    )

data = {
    "sources": sources,
    "gpu_split": gpu["split"],
    "cpu_dev_n": 507,
    "cpu_exact_hits": cpu_exact,
    "cpu_grid": cpu_grid,
    "cpu_test": cpu_test,
    "medians": medians,
    "gpu_grid": gpu["development_sweep"],
    "gpu_dev_exact": gpu["selection"]["exact_dev_accuracy"],
    "distortions": distortions,
    "ivf_grid": ivf["development_sweep"],
    "ivf_test": ivf["baselines"]["heldout_closed"],
    "catalogues": catalogues,
}
(HERE / "measurements.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
