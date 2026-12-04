# Rebuild the retrieval figures

Run this from the unpacked Overleaf project root with Python, Matplotlib and NumPy installed.

```sh
python fma-appendix/data/retrieval-plots/plot.py
```

The script uses the adjacent `measurements.json`. It generates five vector figures. It writes the report artwork to the accompanying appendix figure directory. Fonts are embedded, and PDF creation timestamps are omitted. The original paper used a two-panel inclusion/sweep figure in `scripts/report_figures.py` at commit `cd0c1be84a18f237772c6e930b54410b44b35bc5`. Figure 1(b) puts the twelve settings on one set of axes. For catalogue growth, the two-panel layout follows the original experiment. It shows lookup time on the left and accuracy for both query families on the right.

## Plotted measurements

| Figure | Source and calculation |
|---|---|
| LSH parameter selection | GPU operating points and exact development baseline from [gpu-retrieval-medium.json](https://github.com/ExoHumann/02807_computational_tools_ds/blob/5e9427ee5f83cd32fdd9b5a1c8f40396c3772989/reports/gpu-retrieval-medium.json). Each operating point includes repeated window visits. Development used 2,542 standard clips from 1,961 tracks. The analytic curves assume independent random hyperplanes, independent tables and no extra probes. The four vertical markers are medians over held-out clips with a finite source-window cosine, from [figure1-stats.json](https://github.com/nickiliak/02807_computational_tools_ds/blob/cd0c1be84a18f237772c6e930b54410b44b35bc5/reports/report-evidence/figure1-stats.json). |
| Medium effects | Speed-first LSH and exact from the same Medium GPU report. Accuracy-first family counts come from the frozen LSH rows in [ivf-medium.json](https://github.com/ExoHumann/02807_computational_tools_ds/blob/b35e9525385f7855b7858af046f9540c4dcb5e87/reports/ivf-medium.json). Each set excludes all development track IDs. The extractor checks the sums against all three published outcome totals. |
| Small CPU | Executed [Small CPU notebook](https://github.com/ExoHumann/02807_computational_tools_ds/blob/5e9427ee5f83cd32fdd9b5a1c8f40396c3772989/notebooks/lsh_retrieval.ipynb), cells 3, 5 and 7 (zero-based). The seed-2211 development split contains 507 standard clips. The 1,493 standard and 1,842 TikTok-like test clips exclude the development tracks. The 413 all-three clips are a subset of TikTok-like. Development table values are rounded to three decimal places, held-out accuracy to four. Each displayed fraction and denominator implies one integer correct count. Median search latencies use the notebook's rounded development values. The saved results give exhaustive development accuracy as the horizontal baseline. The CPU LSH setting selected by window comparisons (10 bits, 32 tables, zero extra probes) is a separate operating point from both Medium GPU LSH settings. |
| Medium IVF | Development sweep, exact baseline and held-out accuracies from the same pinned IVF JSON. The nine points use 64, 256 or 1,024 centroids, with 1, 4 or 16 probed lists. Development timings cover 64 warm queries per setting, after upload and index construction. |
| Catalogue growth | Paired [catalogue-growth.json](https://github.com/ExoHumann/02807_computational_tools_ds/blob/d0be3706a8b4a0b7c62e5c60b631fd3fd1abf618/reports/catalogue-growth.json). The same 7,458 standard and 8,992 TikTok-like clips were searched against 24,970 and 105,705 reference tracks. All methods use the frozen Medium head. Timings use 192 interleaved, synchronized, warm single-query lookups on an RTX 4090, with fingerprints already resident on the GPU. Markers give the median and whiskers extend to p95. The small horizontal offset between exact and LSH markers separates ties. |

## Verify or refresh the inputs

With the cited Git objects available in a local team repository, use the standard-library extractor. It reads the pinned files directly with `git show`, cross-checks the splits and correct counts, and rewrites the adjacent JSON. The hashes and source paths are also embedded in that file.

```sh
python fma-appendix/data/retrieval-plots/extract.py /path/to/02807_computational_tools_ds
python fma-appendix/data/retrieval-plots/plot.py
```
