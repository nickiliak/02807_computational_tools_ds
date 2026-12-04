# Recording links

Run `python plot.py` from this folder, or pass its path from another working directory. Matplotlib and the three packaged data files are sufficient. Output is `../../figures/recording-links.pdf`. Overleaf can include the supplied PDF directly.

## Small recording example

The example is distorted query row 115 from FMA Small, source ID 86761 and returned ID 74348. Both IDs are Marco Trovatello's *Be Sweet*. The two waveforms show the underlying original excerpt samples for those IDs. The bars locate the source query crop and the returned reference window on their respective originals. The synthetic distorted query itself is not plotted.

Each row of `waveform.csv` gives the minimum and maximum signed PCM16 value of a 1,200-sample (50 ms) block at 24 kHz. The final partial block retains the remaining samples. Each envelope was computed separately from its own decoded file. Both originals contain 720,065 samples and have identical SHA-256 hashes over all decoded sample bytes. The samplewise maximum absolute difference is zero. `example.json` contains both hashes, timing offsets, track identity and sample count.

## Medium DBSCAN examples

`medium-links.csv` records all eight rows printed by the team notebook's Medium table. The chart shows all eight rows, including identically titled files, instrumental and live variants, differing titles and a cross-artist link. Each score is the strongest linked window cosine shown in the notebook, rounded to six decimals. The 316 links refer to archive track pairs. A link indicates shared or similar acoustic material. Only the Small PCM example above carries a sample-for-sample identity check.

The [team notebook](https://github.com/nickiliak/02807_computational_tools_ds/blob/cd0c1be84a18f237772c6e930b54410b44b35bc5/notebooks/report_findings.ipynb) contains the Small example in zero-based cell 12. Medium cell 24 runs DBSCAN with minimum cosine 0.9 and two points, then prints every 40th row of its linked-track table. It reports 79.9% of 110,320 Medium reference windows as noise and 96% of the 316 linked track pairs sharing an artist. The [Small evidence record](https://github.com/nickiliak/02807_computational_tools_ds/blob/cd0c1be84a18f237772c6e930b54410b44b35bc5/reports/report-evidence/clustering.json) holds full-precision source and returned window offsets.

To independently regenerate the three data files, run `python derive.py PATH_TO_REPOSITORY` with NumPy, Git, the pinned team commit and the decoded arrays in `data/medium/data/processed/audio/{086/086761,074/074348}.npy`. The two tracks also occur in Medium, whose local copies have the same decoded PCM digests as the recorded Small evidence.
