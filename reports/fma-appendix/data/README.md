# Evidence accompanying the appendix

## Figure reproduction

- [GPU projection replay by distortion, LSH timing blocks and temporal voting](figure-replay/README.md)
- [LSH design, catalogue growth, distortion-level LSH and IVF](retrieval-plots/README.md)
- [Landmark curves and acoustic-search misses](original-controls/README.md)
- [Examples of recording links and decoded waveform equality](recording-links/README.md)

## Genre counts

`closed-set-genres.csv` contains exact-search counts for all 16 genres, both catalogues and both query families. The denominator for a genre is the number of clips in that family. Each distinct-song count applies to one family. A song can appear in both families.

`scratchpad-open-set-genres.csv` is the group scratchpad's earlier Medium LSH score-threshold analysis. It counts correctly accepted titles among present clips on a different test panel. Each song supplied two queries. Counts in both CSVs are replayed from the [pinned team evidence](https://github.com/nickiliak/02807_computational_tools_ds/tree/7f7d8b699fbd486e6c94ab712b29b15ba61afcac/reports).

Run `python replay_genres.py PATH_TO_TEAM_CHECKOUT` with NumPy and pandas. The script reads the published Git objects, reproduces the closed-set CSV, and checks every scratchpad open-set row. For the six queried track IDs absent from the searchable lookup table, `extra-query-genres.csv` gives the original FMA top-level genre. These labels were checked against both the processed Medium manifest and the track/genre_top field in the [official FMA metadata](https://github.com/mdeff/fma#data). The extra rows assign labels to two standard and eight TikTok-like clips. They do not add tracks to the search index.

Figure A8 can be regenerated with `python plot_genre_support.py` using Matplotlib and the two accompanying genre CSV files. Its bars show each panel’s genre composition. Table A4 gives correct titles and denominators for individual genres.

## Precision pilot

`precision-pilot.csv` transcribes all five rows of the local run recorded in `data/medium/precision-trial.json`. Empty cosine fields are the original nonfinite FP16 results. Encoder time covers one timed pass after one warm-up. The projection comparison uses the older diagnostic head, so the pilot has no retrieval accuracy measurement. The formatted replay script is `precision_trial.py`. It expects the projectâ€™s GPU environment, the Medium audio archive and the original diagnostic head at `models/projection_head.pt`. The two reference runs used CUDA with cuDNN TF32 allowed. The FP32 and TF32 rows differ in the matrix-multiply TF32 setting. The measured outputs can be read without those inputs.

Original JSON SHA-256: `5f22a5cf5d9f57390954689e8fc3f523f3c0bcd03b15fe6f239c4c4c7cd64d18`. Original script SHA-256: `e1a14bf64e4a661d7002ba5af258ab53b8a8a8386cdeb709ae2d3caaf64b6d69`.

## Source trail

The report footers link to the cited paper, study data or notebook. Some archived study links require access to the project repository. The 12-song coverage figure and paired transitions are available in the [published full-song study](https://github.com/ExoHumann/02807_computational_tools_ds/tree/bcdff97774ff8431b52efc014f8c49e494f7e0a5/experiments/full_length).
