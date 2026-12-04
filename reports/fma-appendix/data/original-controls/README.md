# Held-out verification and acoustic search controls

Run `python draw_controls.py` from this directory (Matplotlib and NumPy).
It writes both PDFs to `../../figures/`. The two JSON files and two CSVs are unmodified
Git blobs from the archived experiments.

## Landmark operating points

The right panel of the [recording identity notebook](https://github.com/ExoHumann/02807_computational_tools_ds/blob/b3d6a10c8efa4b653a5d90c2bade38f052400d87/notebooks/recording_landmarks.ipynb)
plotted correct-title rate against false-accept rate on held-out clips. The
redraw uses the same ten points in counts. The denominators are 512 present
and 512 absent clips, with 256 recording groups per side and two ten-second
queries per group. Reference size was 105,180 tracks. Each method evaluated
the same five distinct LSH candidates. Panel (a) restores the notebook's forced-answer result. Of the 512 present clips, 472 ranked first under cosine, 488 ranked first after verification and 490 included the source in the five candidates.

In order from left to right on each line, the development false-accept targets
were 0.25%, 1%, 2%, 5% and 10%. Held-out (false accepts, correct titles) were
(3, 185), (8, 344), (12, 382), (21, 430), (48, 444) for cosine and
(3, 222), (9, 418), (12, 473), (26, 482), (47, 481) for fusion. Each
marker is a separately fitted rule. Line segments indicate ordering.
[Archived result JSON](https://github.com/ExoHumann/02807_computational_tools_ds/blob/b3d6a10c8efa4b653a5d90c2bade38f052400d87/reports/landmark-results.json)

## Acoustic recovery and timing

The [independent acoustic search notebook](https://github.com/ExoHumann/02807_computational_tools_ds/blob/46b339f1520a5629d039f01b3934ca237beef8d0/notebooks/acoustic_search.ipynb)
showed recognition totals for the full cohort of 512 present clips and
per-query timings. Panel (a) uses the archived `acoustic-results.json`. Pool and first-rank counts come from the closed rule. Accepted counts use the frozen 1% development rule. Panel (c) uses the same 64 paired, warm
RTX 4090 queries. A marker is one decoded-waveform-to-decision measurement,
and the vertical tick gives the median. Capture, file decoding and offline
index construction were outside the timed interval. The dual search used
parallel branches. [Archived timings](https://github.com/ExoHumann/02807_computational_tools_ds/blob/46b339f1520a5629d039f01b3934ca237beef8d0/reports/acoustic-latency.csv)

Panel (b) is a new view of the same experiment's 22 synthetic clips
(21 recording groups) whose source was missing from the original LSH five.
Each symbol represents one clip. The acoustic branch can nominate five
additional groups. An accepted clip received the correct recording at the 1%
development rule. A found-only clip ranked first before rejection and failed
to receive a correct accepted title. A missed clip's source was absent from
the expanded pool. Combined means speed-up, voice-over and compression.
Across the four conditions the expanded pool recovered 13/22, all 13 ranked
first, and nine received a correct accepted title. Widening LSH to ten alone
recovered one of the same 22. These are counts among earlier misses.
[Archived miss-level evidence](https://github.com/ExoHumann/02807_computational_tools_ds/blob/46b339f1520a5629d039f01b3934ca237beef8d0/reports/acoustic-original-misses.csv)

## Linked errors and rejection decisions

Run `python error_figures.py` for A5 and A6 using the bundled `error-counts.json`. Pass `--repo PATH_TO_CHECKOUT` to refresh the counts from the executed report notebook, Medium score-and-gap test and Large recalibration. The script records all three commit IDs and source paths.

## Coverage and confidence intervals

Run `python coverage_and_intervals.py` for A7, A14 and A15. A7 uses all 52 correct-title cells from the known-song 2% rows of the published conditions CSV. A14 uses the all-family rates and confidence limits for each search method in `unknown-songs.json`. A15 uses the all-family paired changes and song-bootstrap confidence limits in `runner-up-margin.json`. Pass `--repo PATH_TO_CHECKOUT` to refresh all three inputs from the pinned Git commits listed in the script. The original artwork remains in the gallery.
