"""Regenerate the derived data from the team's pinned notebook and local decoded FMA files."""

import argparse
import csv
import hashlib
import json
import subprocess
from pathlib import Path
from xml.etree import ElementTree

import numpy as np


FOLDER = Path(__file__).resolve().parent
REVISION = "cd0c1be84a18f237772c6e930b54410b44b35bc5"
RATE = 24000


def write_csv(name, header, rows):
    with (FOLDER / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    repo = parser.parse_args().repository

    def checked_json(path):
        return json.loads(subprocess.check_output(["git", "-C", str(repo), "show", f"{REVISION}:{path}"]))

    evidence = checked_json("reports/report-evidence/clustering.json")["small_dbscan"]["example"]
    ids = [evidence["source_id"], evidence["returned_id"]]
    records = []
    for track in ids:
        name = f"{track:06d}"
        path = repo / "data/medium/data/processed/audio" / name[:3] / (name + ".npy")
        samples = np.load(path, allow_pickle=False)
        checksum = hashlib.sha256(samples.tobytes()).hexdigest()
        assert checksum == evidence["pcm_sha256"][str(track)]
        records.append(samples)
    assert np.array_equal(*records)
    block = 1200
    envelopes = []
    for start in range(0, len(records[0]), block):
        end = min(start + block, len(records[0]))
        row = [start, end]
        for samples in records:
            segment = samples[start:end]
            row.extend([segment.min(), segment.max()])
        envelopes.append(row)
    write_csv(
        "waveform.csv",
        ["start_sample", "end_sample", "source_min", "source_max", "returned_min", "returned_max"],
        envelopes,
    )
    metadata = dict(
        evidence,
        sample_rate=RATE,
        sample_count=len(records[0]),
        maximum_absolute_sample_difference=0,
        window_length_s=10,
    )
    (FOLDER / "example.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    notebook = checked_json("notebooks/report_findings.ipynb")
    cell = notebook["cells"][24]
    html = "".join(
        next(output["data"]["text/html"] for output in cell["outputs"] if "text/html" in output.get("data", {}))
    )
    parsed = ElementTree.fromstring(html[html.index("<table ") : html.index("</table>") + len("</table>")])
    rows = [[field.text for field in row] for row in parsed.findall(".//tbody/tr")]
    assert len(rows) == 8
    write_csv(
        "medium-links.csv",
        ["displayed_row", "artist_a", "title_a", "artist_b", "title_b", "max_similarity", "same_artist"],
        rows,
    )


if __name__ == "__main__":
    main()
