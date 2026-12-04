"""Replay paired exact CUDA identification on Medium. Requires cached embeddings and fingerprints.

Usage: python projection_by_effect.py PATH_TO_02807_CHECKOUT
The original selection and scoring are in the scratchpad check_projection.py.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
import torch
from torch.nn.functional import normalize

OUT = Path(__file__).resolve().parent


def shards(folder, keys):
    parts = {key: [] for key in keys}
    for path in sorted(folder.glob("shard_*.npz")):
        with np.load(path) as shard:
            for key in keys:
                parts[key].append(shard[key])
    return {key: np.concatenate(chunks) for key, chunks in parts.items()}


def vectors(array):
    matrix = torch.as_tensor(array, device="cuda", dtype=torch.float32)
    assert torch.isfinite(matrix).all() and (matrix.norm(dim=1) > 0).all()
    return normalize(matrix)


@torch.inference_mode()
def hits(ref, queries, ids, source):
    nearest = [ids[(batch @ ref.T).argmax(dim=1)].cpu().numpy() for batch in vectors(queries).split(96)]
    return np.concatenate(nearest) == source


def summarize(family, effect, mask, raw, head, source):
    a, b = raw[mask], head[mask]
    return dict(
        family=family,
        effect=effect,
        clips=len(a),
        songs=len(np.unique(source[mask])),
        raw_correct=int(a.sum()),
        trained_correct=int(b.sum()),
        gained=int((~a & b).sum()),
        lost=int((a & ~b).sum()),
    )


def run(repo):
    torch.set_float32_matmul_precision("highest")
    root = repo / "data/medium/data/processed"
    raw = shards(root / "embeddings/clean", ("embeddings", "track_id", "segment_idx", "rms"))
    keep = raw["rms"] >= 0.001
    with np.load(root / "fingerprints/references.npz") as fp:
        for key in ("track_id", "segment_idx", "rms"):
            np.testing.assert_array_equal(raw[key][keep], fp[key])
        ids = torch.as_tensor(fp["track_id"], device="cuda")
        ref_head = vectors(fp["vectors"])
    ref_raw = vectors(raw["embeddings"][keep])
    assert len(ids) == 110320
    with np.load(root / "fingerprints/queries.npz") as fp:
        songs = np.unique(fp["track_id"])
    dev = np.random.default_rng(2211).choice(songs, len(songs) // 4, replace=False)
    rows = []
    print(torch.cuda.get_device_name(), flush=True)
    for family, expected in (
        ("queries", (7458, 6920, 7315, 417, 22)),
        ("queries_tiktok", (8992, 5217, 8411, 3219, 25)),
    ):
        q = shards(root / "embeddings" / family, ("distorted", "track_id", "start_s", "augmentation"))
        with np.load(root / "fingerprints" / (family + ".npz")) as fp:
            for key in ("track_id", "start_s", "augmentation"):
                np.testing.assert_array_equal(q[key], fp[key])
            use = ~np.isin(fp["track_id"], dev)
            source = fp["track_id"][use]
            trained_hits = hits(ref_head, fp["vectors"][use], ids, source)
        raw_hits = hits(ref_raw, q["distorted"][use], ids, source)
        effects = q["augmentation"][use].astype(str)
        aggregate = summarize(family, "all", np.ones(len(source), bool), raw_hits, trained_hits, source)
        assert tuple(aggregate[k] for k in ("clips", "raw_correct", "trained_correct", "gained", "lost")) == expected
        rows.append(aggregate)
        groups = [summarize(family, e, effects == e, raw_hits, trained_hits, source) for e in np.unique(effects)]
        for field in ("clips", "raw_correct", "trained_correct", "gained", "lost"):
            assert sum(r[field] for r in groups) == aggregate[field]
        rows.extend(groups)
        print(family, aggregate, flush=True)
    with (OUT / "projection-by-effect.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    run(parser.parse_args().repo)
