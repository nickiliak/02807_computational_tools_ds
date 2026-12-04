"""Time the frozen encoder on genuine FMA windows while the download completes."""
import bz2
import io
import json
from pathlib import Path
import struct
from time import perf_counter
import zlib

import numpy as np
import torch
from afp.data import load_audio, segment
from afp.embed import MuQBackbone
from afp.fingerprint import load_head

base = Path("data/medium")
archive = next((base / "data/raw").glob("fma_medium.zip*"))
windows = []
with archive.open("rb") as stream:
    while len(windows) < 64:
        sig, _, flags, codec, _, _, crc, compressed, original, n, x = struct.unpack("<4s5H3I2H", stream.read(30))
        assert sig == b"PK\x03\x04" and not flags & 8
        name = stream.read(n).decode()
        stream.read(x)
        raw = stream.read(compressed)
        if not name.endswith(".mp3"):
            continue
        data = bz2.decompress(raw) if codec == 12 else zlib.decompress(raw, -15)
        assert len(data) == original and zlib.crc32(data) == crc
        wave = load_audio(io.BytesIO(data))
        # Use the same signed-int16 quantisation as data.py.
        wave = np.rint(np.clip(wave, -1, 1) * 32767).astype(np.int16).astype(np.float32) / 32768
        win, _ = segment(wave)
        windows.extend(win[:2])
batch = np.stack(windows[:64])
backbone = MuQBackbone("cuda")
head = load_head(Path("models/projection_head.pt")).to("cuda")


def project(array):
    with torch.inference_mode():
        return head(torch.from_numpy(array).to("cuda")).cpu().numpy()


results = []
ref = None
for mode, bs in [("fp32", 16), ("tf32", 16), ("fp16", 16), ("bf16", 16), ("fp16", 32)]:
    try:
        torch.backends.cuda.matmul.allow_tf32 = mode == "tf32"
        torch.backends.cudnn.allow_tf32 = True
        dtype = torch.bfloat16 if mode == "bf16" else torch.float16

        def encode():
            with torch.autocast("cuda", dtype=dtype, enabled=mode in ("fp16", "bf16")):
                return np.concatenate([backbone.encode(batch[i : i + bs]) for i in range(0, 64, bs)])

        encode()
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
        start = perf_counter()
        feats = encode()
        elapsed = perf_counter() - start
        predicted = project(feats)
        if ref is None:
            ref = predicted
        cosine = np.sum(ref * predicted, axis=1)
        result = dict(
            mode=mode,
            batch_size=bs,
            ms_per_window=1000 * elapsed / len(batch),
            minimum_projected_cosine=float(cosine.min()),
            mean_projected_cosine=float(cosine.mean()),
            peak_gib=torch.cuda.max_memory_allocated() / 2**30,
            finite=bool(np.isfinite(feats).all()),
        )
    except (RuntimeError, ValueError) as exc:
        result = dict(mode=mode, batch_size=bs, error=str(exc)[:180])
    results.append(result)
    print(json.dumps(result), flush=True)
(base / "precision-trial.json").write_text(json.dumps(results, indent=2))
