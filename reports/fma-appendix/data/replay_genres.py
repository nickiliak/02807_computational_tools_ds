"""Rebuild the appendix genre table from the pinned evaluation. Requires numpy and pandas.

Usage: python replay_genres.py PATH_TO_TEAM_CHECKOUT
The checkout must contain commit 7f7d8b6. No music, model or GPU is needed.
"""
import argparse
import io
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd

COMMIT = "7f7d8b699fbd486e6c94ab712b29b15ba61afcac"
OUT = Path(__file__).resolve().parent


def read_artifact(repo, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", f"{COMMIT}:reports/{path}"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    repo = parser.parse_args().repo
    searchable = (
        pd.read_csv(io.BytesIO(read_artifact(repo, "appendix/medium-track-genres.csv.gz")), compression="gzip")
        .set_index("track_id")
        .genre
    )
    extra = pd.read_csv(OUT / "extra-query-genres.csv").set_index("track_id").genre
    labels = pd.concat([searchable, extra], verify_integrity=True)
    table = searchable.value_counts().rename("catalogue_tracks").to_frame()
    with np.load(io.BytesIO(read_artifact(repo, "report-evidence/predictions.npz"))) as pred:
        for family in ("standard", "tiktok"):
            ids = pred[f"{family}_truth"]
            rows = pd.DataFrame({"track_id": ids, "genre": labels.loc[ids].to_numpy()})
            for size in ("medium", "large"):
                rows[size] = pred[f"{size}_{family}_exact"] == ids
            counts = rows.groupby("genre").agg(
                songs=("track_id", "nunique"),
                clips=("track_id", "size"),
                medium_correct=("medium", "sum"),
                large_correct=("large", "sum"),
            )
            table = table.join(counts.add_prefix(f"{family}_"))
    assert len(table) == 16 and not table.isna().any().any()
    assert tuple(
        table.sum()[
            [
                "standard_clips",
                "standard_medium_correct",
                "standard_large_correct",
                "tiktok_clips",
                "tiktok_medium_correct",
                "tiktok_large_correct",
            ]
        ]
    ) == (7458, 7315, 7185, 8992, 8411, 8095)
    table.to_csv(OUT / "closed-set-genres.csv", index_label="genre", lineterminator="\n")
    # Check the earlier, thresholded LSH study independently of the closed-set experiment.
    scores = pd.read_csv(
        io.BytesIO(read_artifact(repo, "appendix/unknown-song-scores.csv.gz")),
        compression="gzip",
        dtype={"lsh_score": "float32"},
    )
    rules = json.loads(read_artifact(repo, "appendix/unknown-songs.json"))["evaluation"]
    rule = next(
        row
        for row in rules
        if (row["method"], row["metric"], row["family"]) == ("lsh", "correct known acceptance", "all")
    )
    present = scores.loc[(scores.phase == "test") & scores.known].copy()
    present["genre"] = labels.loc[present.track_id].to_numpy()
    present["accepted_correct"] = (present.lsh_track == present.track_id) & (present.lsh_score >= rule["threshold"])
    counted = present.groupby("genre").agg(
        known_test_tracks=("track_id", "nunique"),
        known_queries=("track_id", "size"),
        correct_accepted=("accepted_correct", "sum"),
    )
    archived = pd.read_csv(OUT / "scratchpad-open-set-genres.csv").set_index("genre")
    pd.testing.assert_frame_equal(
        archived.sort_index(), table[["catalogue_tracks"]].join(counted).sort_index(), check_names=False
    )
    print("Verified 16 genres, 16,450 closed-set queries and 1,024 score-gated present queries.")


if __name__ == "__main__":
    main()
