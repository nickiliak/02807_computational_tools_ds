"""Cosine between each Medium query and the best window of its own track, plus the overall top-1.

Input for Figure 1 of the report. Extract the Medium fingerprint ZIP of release v0.3 into a folder, then run

    uv run python scripts/report_match_angles.py <release folder> <analysis folder>
"""
import json
import sys
from pathlib import Path

import numpy as np

root = Path(sys.argv[1])
out = Path(sys.argv[2])
fp = root / "data/medium/data/processed/fingerprints"
refs = np.load(fp / "references.npz")
R = refs["vectors"].astype(np.float32)
T = refs["track_id"]
order = np.argsort(T, kind="stable")
Ts = T[order]
result = {}
for name in ["queries", "queries_tiktok"]:
    q = np.load(fp / f"{name}.npz", allow_pickle=True)
    print(name, list(q.keys()))
    Q = q["vectors"].astype(np.float32)
    truth = q["track_id"]
    aug = q["augmentation"].astype(str)
    true_cos = np.full(len(Q), np.nan, dtype=np.float32)
    top_cos = np.empty(len(Q), dtype=np.float32)
    top_track = np.empty(len(Q), dtype=T.dtype)
    for s in range(0, len(Q), 512):
        S = Q[s : s + 512] @ R.T
        best = S.argmax(1)
        top_cos[s : s + 512] = S[np.arange(len(best)), best]
        top_track[s : s + 512] = T[best]
        for i in range(len(best)):
            lo, hi = np.searchsorted(Ts, truth[s + i], "left"), np.searchsorted(Ts, truth[s + i], "right")
            if hi > lo:
                true_cos[s + i] = S[i, order[lo:hi]].max()
    np.savez(out / f"{name}-angles.npz", true_cos=true_cos, top_cos=top_cos, correct=top_track == truth, aug=aug)
    summary = {}
    for a in sorted(set(aug)):
        m = aug == a
        tc = true_cos[m]
        summary[a] = {
            "n": int(m.sum()),
            "top1": float((top_track[m] == truth[m]).mean()),
            "searchable": int(np.isfinite(tc).sum()),
            "true_cos_median": float(np.nanmedian(tc)),
            "true_cos_p10": float(np.nanpercentile(tc, 10)),
        }
    result[name] = {"top1": float((top_track == truth).mean()), "n": len(Q), "by_aug": summary}
(out / "angles-summary.json").write_text(json.dumps(result, indent=1))
print(json.dumps(result, indent=1))
