# What changed from v3

Recognising a distorted recording among 105,705 tracks

This comparison follows the five visible pages of the uploaded main_v3.pdf. It shows complete paragraphs, headings and captions. The exhibit pages reproduce the original and revised artwork. The final inventory identifies the supplementary material added after v3.

Plain text is shared wording. <del>Struck-through text</del> was removed. <ins>Underlined text</ins> was added.

## Where to look first

Of 31 matched title, heading and prose blocks, 13 retain their wording after typesetting normalization. The other matched blocks are marked in full below. The original demo footnote, exhibits and table are compared separately.

The following original passages are shown as full deletions: Other course topics.

The 18 numerical cells in the catalogue table are preserved. The replacement Figure 2 evaluates the projection head by distortion. The catalogue-growth comparison formerly in Figure 2 moves to Figure A3.

The revision reports 92 versus 374 correct matches out of 468 outside-excerpt clips in the results. The code section now names the repository and release tag and points readers to the demo. Figure A6 carries the 4 kHz duplicate-recording check.

The contributions and AI disclosure retain their wording.

### Reading conventions

Paragraph wrapping, citation superscripts, typographic apostrophes, mathematical spacing and font emphasis are normalized for the text comparison. Revised sources are named below the passage that cites them. Exhibit numbers refer to the appropriate edition. Page references in the prose headings follow v3; the footer numbers belong to this review.

## Original page 1

### Title block · Same wording

Recognising a distorted recording among 105,705 tracks

02807 Computational Tools for Data Science, final project

Felix Lund Frandsen Nikolaos Iliakis Krzysztof Kisiel Konstantinos Tzimoulias

DTU, 4 December 2026

### Summary · Revised

Summary. We identify the source song of a distorted ten-second clip in the Free Music Archive (FMA) and measure what a fourfold larger catalogue does to accuracy and search cost. <del>Our technique from outside the course is</del> <ins>With</ins> neural audio <del>fingerprinting:</del> <ins>fingerprinting,</ins> a frozen music model (MuQ) <del>plus</del> <ins>and</ins> a <del>projection</del> head we trained <del>turns</del> <ins>turn</ins> each window into a 256-number fingerprint. We search <del>the</del> fingerprints with <del>our own</del> angular locality-sensitive hashing (LSH) and a k-means inverted-file (IVF) index, and use DBSCAN to find tracks that share audio. Among 105,705 <del>tracks</del> <ins>tracks,</ins> the fingerprint identifies <del>90.0% of</del> <ins>nine in ten</ins> held-out TikTok-like <del>clips, and</del> <ins>clips.</ins> LSH keeps <del>that</del> <ins>about the same</ins> accuracy at <del>2.3×</del> <ins>2.31×</ins> the <del>speed of exhaustive search per query. Sections 1–3 cover problem, data and fingerprint, 4 the course algorithms, 5–6 evaluation and results, 7 our verdict.¹</del> <ins>single-query lookup speed.</ins>

### Demo footnote · Removed from the page foot

<del>¹An interactive demo of the recognition results is in explorer/ in the repository.</del>

The revised Code paragraph on page 4 directs readers to the demo.

### Section heading · Unchanged

1. Problem and motivation

### Listener’s question · Revised

A listener wants the title of a song playing under someone’s voice in a short video. Platforms such as TikTok speed songs up, mix in speech and re-encode them, so a fingerprint must survive these changes while still separating different recordings. Every added song is another plausible wrong answer, and comparing a clip with every recording costs time. <del>We ask</del> <ins>As the catalogue grows,</ins> how well <ins>can ten seconds identify</ins> a <del>ten-second excerpt identifies its source, and</del> <ins>song,</ins> how much search <ins>can</ins> an <del>approximate</del> index <del>can</del> skip, <del>as</del> <ins>and when should</ins> the <del>catalogue grows from 25,000 to 106,000 tracks.</del> <ins>matcher withhold a title?</ins>

### Section heading · Unchanged

2. Data

### Recordings and windows · Revised

We <ins>chose FMA for its open licences, metadata and</ins> use <del>FMA (Defferrard et al., ISMIR 2017) because it is open, large, licensed, has metadata, and is what our</del> <ins>in the</ins> reference <del>paper evaluates on.</del> <ins>paper.</ins> We downloaded the <del>official</del> Medium (25,000 clips, 22 GiB) and Large (106,574 clips, 93 GiB) archives <del>of 30-second MP3s</del> and checked their published SHA-1 <del>sums; Large contains Medium. Our pipeline decodes each clip straight from the zip</del> <ins>sums (Large includes Medium). Each track contributes just one 30-second excerpt, so a listener may hear a passage we never indexed. In preprocessing (215 s for Medium), we decode</ins> to 24 kHz mono <del>(MuQ’s input rate),</del> in <del>parallel and resumably; Medium took 215 s. We</del> <ins>parallel,</ins> cut ten-second windows every five seconds and drop near-silent ones (RMS below 0.001), <del>because all silent windows share one fingerprint and would match across tracks.</del> <ins>where unrelated recordings can sound alike.</ins> This leaves 110,320 windows from 24,970 Medium tracks and 464,464 from 105,705 Large tracks. <del>We publish derived fingerprints, not audio.</del> Rock and Electronic make up 53.7% of <del>Medium, so averages mostly describe two genres.</del> <ins>searchable Medium tracks (Table A4).</ins>

Revised source notes · Defferrard et al. (2017), FMA  /  preprocessing log

### Section heading · Unchanged

3. The fingerprint (technique outside the course)

### Encoder and projection head · Material clarification

Neural audio fingerprinting, following Singh et <del>al. (2025),</del> <ins>al.,</ins> learns a representation in which a clip and its distorted copy are close and different recordings are far apart. <del>A</del> <ins>MuQ, a</ins> frozen <del>MuQ encoder, a self-supervised</del> music <del>transformer (open checkpoint),</del> <ins>transformer,</ins> maps each window to 1,024 features, the last layer averaged over time. A projection head (1,024 → 4,096 → 256, ELU) outputs a unit vector, so a dot product is a cosine. MuQ beat MERT <del>in</del> <ins>on</ins> the paper’s <del>frozen setting</del> <ins>5,000-reference benchmark</ins> (83.9% against 70.9% top-1), and freezing it <del>means</del> <ins>lets us cache</ins> its <del>features are computed once and cached, which makes training the head cheap.</del> <ins>features.</ins> Only the head is <del>trained, contrastively: in</del> <ins>trained:</ins> each <del>batch every</del> clean window must <del>be</del> <ins>rank</ins> closer to its <del>own</del> distorted copy than to <del>any other window</del> <ins>others in the batch</ins> (symmetric InfoNCE, temperature 0.1, AdamW, batch 512, 30 epochs, 50,000 pairs).

Revised source notes · Singh et al. (2025), neural audio fingerprints, Table 1  /  OpenMuQ, pretrained MSD checkpoint

## Original page 2

### Training and test distortions · Revised

Training distortions are time stretch, pitch shift, coloured noise, reverb, band-, high- and low-pass filters, echo and voice-over. Test queries add TikTok-like effects: sped-up playback (1.1–1.5×, pitch rises), speech over the music (−5 to +10 <del>dB)</del> <ins>dB music-to-speech ratio)</ins> and MP3 compression (27–40 kbit/s), alone and all three combined. Sped-up playback and compression never appear in training, and test speech uses other LibriSpeech speakers. Training pairs come from a seeded 20% of tracks and queries from the other 80%. <del>Unlike the paper we use synthetic noise and reverb, no Encodec compression, and bfloat16 features.</del>

Revised source notes · Panayotov et al. (2015), LibriSpeech

### Section heading · Unchanged

4. Course algorithms and why they fit

### Locality-sensitive hashing · Material clarification

Similar items (LSH). MinHash needs sets and Jaccard similarity; our fingerprints are dense vectors compared by cosine. We use random hyperplanes (MMDS §3.7): one sign bit agrees for vectors at angle θ with probability p = 1 − θ/π, so ANDing b bits into a key and ORing T tables makes a window a candidate <ins>under independent bits and tables</ins> with probability 1 − (1 − pᵇ)ᵀ. We <del>add multi-probe (buckets reached</del> <ins>probe nearby buckets</ins> by flipping the <del>query’s</del> least certain <del>bits)</del> <ins>bits</ins> and rerank candidates by exact cosine, in NumPy with Numba and in CUDA (CPU <del>sweep:</del> <ins>sweep,</ins> Figure A2). <del>On</del> <ins>We swept 12 settings on</ins> 2,542 standard development <del>clips,</del> <ins>clips</ins> from 1,961 tracks kept out of every <del>test, we swept 12 settings, and the</del> <ins>test. The</ins> rule “fastest within 0.5 points of <del>exhaustive”</del> <ins>exact”</ins> picked 14 bits × 32 tables <ins>and three extra probes</ins> (Figure <del>1b).</del> <ins>1(b)).</ins> On held-out TikTok-like clips it lost 4.0 points, and on the three effects combined it found 66.8% against 79.2%. Figure <del>1a</del> <ins>1(a)</ins> shows <del>why: a</del> <ins>why. At the median source cosine of 0.64 for</ins> combined <del>clip’s median cosine to its own song is 0.64, where a 14-bit key makes</del> <ins>effects, the chance of reaching</ins> the best <ins>source</ins> window <del>a candidate</del> <ins>before probing is 0.29</ins> with <del>probability 0.29</del> <ins>14 bits</ins> and <ins>32 tables, but 0.92 with</ins> 10 bits <del>with</del> <ins>and</ins> 64 <del>tables 0.92 (before probing).</del> <ins>tables.</ins> We <del>therefore</del> froze 10 bits, 64 tables and <del>3</del> <ins>three</ins> extra probes <del>per table, which</del> <ins>for Large. It</ins> matched <del>exhaustive</del> <ins>exact</ins> accuracy on every Medium <del>family.</del> <ins>family, visiting a third of Medium per query, repeats counted.</ins> We chose it after seeing held-out results, so it is <del>exploratory, and its price is that a query’s window visits, repeats counted, equal a third of the catalogue.</del> <ins>exploratory.</ins>

Revised source notes · Charikar (2002), angular hashing  /  Lv et al. (2007), multi-probe LSH

### Clustering methods · Revised

General clustering (k-means, DBSCAN, Davies–Bouldin). <del>Our spherical</del> <ins>Spherical</ins> k-means (unit <del>centroids; k-means++ seeding on CPU, a seeded sample on GPU)</del> <ins>centroids)</ins> serves as an IVF index: a query scans only the lists of its nearest centroids. Of nine settings, <del>the</del> <ins>probing 16 of 256 lists was</ins> fastest within 0.5 points <del>on</del> <ins>of exact</ins> development <del>clips was 256 centroids with 16 lists probed:</del> <ins>accuracy, scanning</ins> about 6% of <del>the</del> windows <del>and 0.7 MB of extra memory, against 29 MB for LSH.</del> <ins>(Figure A4).</ins> DBSCAN with a cosine neighbourhood (similarity at least 0.9, two points) finds tracks that share audio: <del>unique music becomes</del> <ins>isolated windows become</ins> noise, and a cluster spanning several tracks links them. <del>Density clustering fits because the number of groups is unknown and most music has</del> <ins>DBSCAN needs</ins> no <del>near neighbour; two points suffice because one near-identical pair of windows is the signal.</del> <ins>preset group count.</ins> All three are our own code, tested against scikit-learn.

Revised source notes · DTU 02807, Week 6 clustering  /  Dhillon and Modha (2001), spherical clustering  /  Ester et al. (1996), DBSCAN

## Original page 3

### Other course topics · Deleted in full

<del>Topics we did not use. Frequent itemsets need baskets and MapReduce a cluster. Louvain’s modularity cannot show that a community shares audio; a DBSCAN link of near-identical windows can.</del>

### Section heading · Unchanged

5. Evaluation

### Evaluation design · Revised

We compare <del>exhaustive</del> <ins>exact</ins> cosine search, LSH and IVF on <del>identical held-out queries:</del> <ins>the same</ins> 7,458 standard and 8,992 TikTok-like <del>clips, against Medium and Large.</del> <ins>clips.</ins> Medium’s <del>windows are unchanged inside Large and</del> <ins>windows,</ins> the head and <ins>the</ins> queries <del>are fixed, so a difference measures</del> <ins>stay fixed inside Large. Only</ins> the <del>80,735</del> extra <del>competitors.</del> <ins>competitors can change the exact result.</ins> A query is correct if its best window belongs to its source track. <del>Lookup time is the median of</del> <ins>We timed</ins> 192 <ins>warm</ins> single queries <del>and throughput uses batches of 128,</del> on one RTX <del>4090</del> <ins>4090, starting</ins> with the <ins>fingerprint and</ins> index <del>in GPU memory, excluding decoding and MuQ.</del> <ins>on the GPU.</ins> Confidence intervals resample songs (paired bootstrap).

### Section heading · Unchanged

6. Results

### Training results · Revised

Training helps. On <del>the</del> <ins>Medium’s</ins> 8,992 TikTok-like clips, <del>exhaustive</del> <ins>exact</ins> search identified 5,217 with raw MuQ features (58.02%) and 8,411 with the trained fingerprint (93.54%); 3,219 answers were corrected and 25 broken (gain 35.52 points, 95% interval 34.52–36.56). On standard clips the gain was 5.30 points. <del>Training,</del> <ins>Figure 2 shows the gain by distortion for the whole head, since training,</ins> architecture and dimension change <del>together here, so this credits the whole head. On Medium, standard effects score 96.6–98.9%, single TikTok-like effects 97.3–98.6% and all three combined 79.2% (Figure A1).</del> <ins>together.</ins>

### Catalogue growth · Revised

Scale costs accuracy; indexes cost little. Adding 80,735 tracks cost <del>exhaustive</del> <ins>exact</ins> search 130 standard and 316 TikTok-like correct answers, and no wrong answer became <del>right.</del> <ins>right (Figure A3).</ins>

### Single queries and batches · Revised

<ins>On Large,</ins> LSH <del>kept exhaustive accuracy at</del> <ins>gave a</ins> 2.31× <ins>speedup per lookup. Skipping a competitor or breaking a tie can change</ins> the <del>single-query speed on Large,</del> <ins>winner: LSH gained a net ten standard titles</ins> and <ins>sixteen TikTok-like titles over exact search.</ins> IVF was fastest <del>(4.7×) at a cost of 0.4–0.6</del> <ins>(4.7×), giving up 0.35–0.56 accuracy</ins> points. <del>In batches of 128 exhaustive</del> <ins>Exact</ins> search <del>won: a dense matrix product suits the GPU, while our LSH makes scattered reads worth a third of Medium’s catalogue. The speed-first 14 × 32 index, visiting 1.3%, did beat exhaustive search</del> <ins>won</ins> in batches on <ins>Large: one matrix product scores many queries at once. Speed-first LSH won on</ins> Medium <del>(1.10 million against 366,000 queries/s). LSH’s edge on Large (10 and 16 clips) is no real advantage: an approximate search can skip a competing track or break a tie differently. A rerun from the released data reproduced every accuracy count.</del> <ins>(Figure A10).</ins>

### Full-song coverage · Added results paragraph, revised page 3

<ins>Which part of the song? Extending 12 tracks from 30-second excerpts to full songs raised correct matches from 92 to 374 of 468 clips outside those excerpts. Inside, it gained just four (Table A3).</ins>

## Original page 4

### Candidate verification · Material clarification

Where the errors are. <del>On</del> <ins>Exact search missed 52 of</ins> 512 Large <ins>TikTok-like</ins> development <del>songs,</del> <ins>queries, but</ins> the right song <del>was</del> <ins>still ranked</ins> in the top five for <del>35 of 52 TikTok-like misses, and</del> <ins>35. Of the other 17,</ins> 16 <ins>combined all three effects. Could a second check pick the right song? We kept duplicate recordings on the same side</ins> of the <del>17 outside were all-three combinations. Re-ranking</del> <ins>split and tested 512 fresh present clips. Checking</ins> five LSH candidates <del>with</del> <ins>for</ins> spectral <del>landmarks (Wang, 2003: spectrogram peak pairs voting for</del> <ins>peaks at</ins> a <ins>common</ins> time <del>offset)</del> <ins>offset</ins> raised <del>top-1</del> <ins>correct first choices</ins> from 472 to 488 <del>of 512 fresh clips (duplicates merged) and the median</del> <ins>before rejection. Median</ins> time from decoded audio to answer <ins>rose</ins> from 13.9 to 16.7 <del>ms.</del> <ins>ms (Table A1).</ins>

Revised source notes · candidate ranks  /  Wang (2003), landmark matching

### Recording identity · Material clarification

Which songs share audio. On Medium, DBSCAN <del>labelled 79.9% of windows noise and</del> linked 316 track pairs, 96% by the same <del>artist. Of</del> <ins>artist, and labelled 79.9% of windows noise. Half</ins> the <del>Medium misses, 72 of 143</del> standard <del>and 68 of 581 TikTok-like ones</del> <ins>misses (72/143)</ins> returned a <ins>track</ins> linked <del>track,</del> <ins>to the source by similar audio, compared with 68/581 TikTok-like misses. Duplicates, alternate versions and songs that share only a passage can all produce</ins> such <del>as</del> <ins>a link. On Small,</ins> two IDs of Marco Trovatello’s Be Sweet <del>with</del> <ins>have</ins> identical <del>decoded samples: half of the standard errors are a duplicate or version of the right song. On Small (an</del> <ins>samples (Figure A9). With that</ins> earlier <del>head),</del> <ins>head,</ins> Davies–Bouldin <del>kept falling</del> <ins>fell</ins> as k <del>grew (4.0 at 32 clusters, 2.8 at 1,024) and k-means barely followed</del> <ins>grew, yet</ins> genre <ins>agreement was low</ins> (NMI <del>0.27): fingerprints separate recordings, not</del> <ins>0.27). Fingerprints distinguish recordings better than</ins> styles, so <del>the speed–accuracy trade-off sets k.</del> <ins>we chose k by search speed and accuracy.</ins>

Revised source notes · Davies and Bouldin (1979), cluster separation

### Unknown songs · Material clarification

Declining absent songs. <del>The best cosine always names some song.</del> <ins>Even when the song is absent, the closest match still has a title.</ins> We removed 1,024 <del>songs from</del> Medium <ins>tracks</ins> and fitted thresholds <ins>to a 1% false-accept target</ins> on development <del>songs for at most 1% false accepts.</del> <ins>songs.</ins> On <ins>the</ins> test <del>songs,</del> <ins>set,</ins> a cosine cutoff of 0.834 <del>gave</del> <ins>identified</ins> 538 <del>correct titles for</del> <ins>of</ins> 1,024 present clips and accepted 4 of 1,024 absent clips. <del>Also requiring a</del> <ins>Using the winner’s</ins> lead over the <del>second-best</del> <ins>next</ins> song let <ins>us</ins> lower <del>cosines through:</del> <ins>the cutoff:</ins> 731 correct (+18.9 points, 95% interval 16.3–21.4) for 11 false accepts. On Large <del>this</del> <ins>the same</ins> rule gave 691 correct <ins>and 23 false accepts. Refitting cut false accepts to eight</ins> but <del>accepted 23 absent clips; refitting cut that to 8 and the</del> <ins>retained only 336</ins> correct titles <del>to 337. Four of ten development false accepts were the “absent” recording under another ID.</del> <ins>with exact search and 337 with LSH (Figure A6).</ins>

Revised source notes · Medium decisions

### Section heading · Unchanged

7. Did it work?

### Conclusion · Material clarification

<del>For recognition, yes</del> <ins>Yes, when the song is in the catalogue. On Large, the best match was right for nine in ten synthetic TikTok-like clips. Indexing the rest of a song often recovered passages the excerpt alone had missed. LSH and IVF sped up single lookups</ins> on <del>our synthetic distortions: the</del> <ins>Large, while exact search won in batches. All three looked up a</ins> fingerprint <del>identifies 93.5% of held-out TikTok-like clips among 24,970 tracks and 90.0% among 105,705, against 58.0% for raw MuQ features. It fails mostly when speed, speech and compression combine and push</del> <ins>in under</ins> a <del>clip’s cosine</del> <ins>millisecond. A separate test took 13.9 ms from waveform</ins> to <del>its own song down among other songs. The index gains are real but conditional: they help single lookups, not bulk search; LSH matches exhaustive accuracy partly by visiting a third</del> <ins>answer, so speeding up lookup alone can save little</ins> of the <del>catalogue; and at 464,464 windows exhaustive</del> <ins>listener’s wait. Knowing when to stay quiet is harder. At the same 1% development target, exact</ins> search <del>still takes under a millisecond</del> <ins>correctly named 71%</ins> of <del>the 13.9 ms a full answer needs. Indexes pay off more in larger catalogues, which we did not test. Declining unknown songs is the weak point: at a 1% false-accept budget</del> <ins>present clips on Medium but</ins> only <del>33–71% of present-song clips get a title.</del> <ins>33% after recalibration on Large.</ins>

### Limits · Revised

Limits. All distortions are <del>synthetic; no</del> <ins>synthetic, leaving</ins> phone recordings <del>were tested. Splits are by track, so an artist can</del> <ins>untested. Our track split allows artists to</ins> appear in <del>training</del> <ins>both sets,</ins> and <del>test. The</del> <ins>our</ins> open MuQ checkpoint differs from <del>the paper’s, so we do not reproduce its numbers.</del> <ins>Singh et al.’s.</ins>

### Section heading · Heading edited

<del>Appendix: code</del> <ins>Code</ins> and contributions

### Code · Revised

Code. <del>Repository: github.com/nickiliak/02807_computational_tools_ds. Its</del> <ins>In nickiliak/02807_computational_tools_ds, run uv sync, then the report</ins> notebook <del>notebooks/report_findings.ipynb runs</del> <ins>(about a minute</ins> on <del>a</del> CPU after <del>uv sync (Run All: about a minute plus a one-time 160 MB</del> download). It <del>runs our LSH, k-means index and DBSCAN on</del> <ins>uses v0.3-fingerprints. Readers can try a clip in</ins> the <del>released fingerprints (release v0.3-fingerprints, with checksums), performs a real lookup and recomputes the tables from saved predictions. The README documents full reruns.</del> <ins>demo.</ins>

Revised source notes · report notebook  /  fingerprint release  /  Interactive music recognition demo

### Contributions · Unchanged

Contributions. Nikolaos Iliakis and Konstantinos Tzimoulias, together: data pipeline, distortions, MuQ fingerprint pipeline and projection-head training; Nikolaos Iliakis also set up the repository. Krzysztof Kisiel: LSH (CPU and CUDA), IVF, catalogue growth to Large, evidence and notebook. Felix Lund Frandsen: k-means and the CPU IVF index, DBSCAN and Davies–Bouldin with tests, and the duplicate-version analysis.

### Generative AI disclosure · Unchanged

Use of generative AI. We used generative AI models from OpenAI and Anthropic as coding assistants, to write and refactor parts of the code and to find and fix bugs, and to help with the wording and figures of this report and its appendix.

# Catalogue table

Original page 3 · Revised Table 1, page 3

All six measures and all three method rows are retained. The method label “Exhaustive” becomes “Exact”; “standard” becomes “Standard”; the new header names the method column. The revised table has a number, a title and an explanatory note.

| Method in v3 → revised | Medium standard % | Medium TikTok-like % | Large standard % | Large TikTok-like % | Large lookup ms | Large batch queries/s |
| --- | --- | --- | --- | --- | --- | --- |
| Exhaustive → Exact | 98.08 | 93.54 | 96.34 | 90.02 | 0.585 | 95,267 |
| LSH | 98.08 | 93.54 | 96.47 | 90.20 | 0.253 | 7,057 |
| IVF | 97.53 | 92.77 | 95.99 | 89.46 | 0.124 | 89,420 |

### Added table title and note

<ins>Table 1. Accuracy and lookup cost by search method. Lookup is the median for one fingerprint. Throughput uses batches of 128. LSH uses the accuracy-first setting. Bold marks the best Large result.</ins>

Revised source notes · catalogue benchmark  /  GPU replay

## Original appendix heading

### Page 5 heading · Revised

<del>Appendix: supplementary figures</del> <ins>Appendix. LSH operating points</ins>

Figures A1 and A2 retain their study subjects and position in the appendix. The revised edition also includes an exhibit guide, additional experiments and a reference section.

# Figure 1 in v3

Original page 2 · Revised Figure 1, page 2 · Redrawn artwork

Panel (a) retains the v3 question, “Can a distorted clip reach its own song?”, and shows the inclusion curves and median markers. Panel (b) shows the Medium development sweep and labels the selected settings.

**Uploaded v3 · Figure 1**

Uploaded main_v3.pdf, page 2, Figure 1 (full artwork)
<!-- PDF artwork bounds, points from lower left: 62.36 228.92 532.93 383.62 -->

**Revised report · Figure 1**

[Open the complete revised Figure 1](../fma-appendix/figures/lsh-design.pdf)

### Caption and explanatory note

Figure 1. LSH <ins>parameter selection</ins> on Medium. <del>(a) Chance that a clip’s best window of its own song becomes a candidate; dotted</del> <ins>Dotted</ins> lines mark <del>the</del> <ins>each effect’s</ins> median <del>held-out clip per TikTok-like effect. (b) Development accuracy against window visits per query, repeats counted.</del> <ins>in (a). In (b), exact search identified 2,485 of 2,542 clips. Visits count repeats.</ins>

Revised source notes · Medium LSH sweep  /  source-window scores

Original artwork labels and printed data (axis tick marks omitted):

```text
a  Can a distorted clip reach its own song?
P(candidate), no extra probes
Cosine between clip and its own song's best window
10 bits × 64 tables
14 bits × 32 tables
all three	sped up	voice-over	MP3
0.92	0.29
b  Development sweep (2,542 clips)
Development top-1 (%)
Window visits per query (% of catalogue size)
exhaustive search
14 × 32, 3 probes: fastest within 0.5 pts
10 × 64, 3 probes: frozen for Large
```

# Figure 2 in v3

Original page 3 · Revised Figure A3, page 6 · Redrawn artwork

The catalogue comparison is now Figure A3. The revised plate retains the same queries and both catalogue sizes and shows median lookup with its 95th percentile. Revised Figure 2, on the following plate, answers a different question.

**Uploaded v3 · Figure 2**

Uploaded main_v3.pdf, page 3, Figure 2 (full artwork)
<!-- PDF artwork bounds, points from lower left: 62.36 92.20 532.93 236.11 -->

**Revised report · Figure A3**

[Open the complete revised Figure A3](../fma-appendix/figures/catalogue-growth.pdf)

### Caption and explanatory note

Figure <del>2. The same held-out clips against both catalogues: (a) standard clips, (b) TikTok-like clips, (c) one query on an RTX 4090 (median;</del> <ins>A3. Identification and lookup time as</ins> the <del>whisker reaches</del> <ins>catalogue grows. Large adds 80,735 searchable tracks. In panel (a), points give median GPU lookup time and whiskers reach</ins> the 95th <del>percentile).</del> <ins>percentile across 192 single queries. Panel (b) uses different line styles for top-1 accuracy on the 7,458 standard and 8,992 TikTok-like queries. Both catalogues use the same clips. Small horizontal offsets separate methods with equal accuracy.</ins>

Revised source notes · catalogue benchmark

Original artwork labels and printed data (axis tick marks omitted):

```text
Exhaustive	LSH	IVF
a  Standard clips
Correct track (%)
Medium
24,970 tracks
Large
105,705 tracks
b  TikTok-like clips
Medium
24,970 tracks
Large
105,705 tracks
c  Lookup time
One query (ms)
Medium
24,970 tracks
Large
105,705 tracks
0.585	0.253	0.124
```

# New main Figure 2

Added artwork and caption · Revised page 3

The projection comparison uses exact search on Medium. It gives the raw and trained accuracy, the number of clips for each effect and the paired TikTok-like gains and losses. It takes the main-text slot previously occupied by catalogue growth.

**Revised report · Figure 2**

[Open the complete revised Figure 2](../fma-appendix/figures/projection-gain.pdf)

<ins>Figure 2. Fingerprint accuracy by distortion on Medium. The head gained 1,454 correct titles under the combined effects and nine under MP3 alone.</ins>

Revised source notes · paired fingerprint results  /  counts by distortion

# Figure A1 in v3

Original page 5 · Revised Figure A1, page 5 · Redrawn artwork

The original shows exhaustive and speed-first search. The revised artwork also plots accuracy-first LSH. The printed distortion counts and the original two operating points remain comparable.

**Uploaded v3 · Figure A1**

Uploaded main_v3.pdf, page 5, Figure A1 (full artwork)
<!-- PDF artwork bounds, points from lower left: 62.36 492.11 533.13 743.95 -->

**Revised report · Figure A1**

[Open the complete revised Figure A1](../fma-appendix/figures/medium-distortions.pdf)

### Caption and explanatory note

Figure A1. <del>Held-out</del> Medium <ins>identification by distortion. On 2,035</ins> clips <del>identified, per distortion, by exhaustive search and by the</del> <ins>with all three effects,</ins> speed-first LSH <del>that Section 4 set aside. The frozen 10 bits × 64 tables index is not drawn: it returned the same track as exhaustive</del> <ins>identified 66.8% and exact</ins> search <del>for all but 4</del> <ins>79.2%. Accuracy-first LSH agreed with exact search on 16,446</ins> of <del>the</del> 16,450 <del>clips. The columns on the right repeat the two accuracies (%) and give the number of clips.</del> <ins>IDs. Both settings used three extra probes per table.</ins>

Revised source notes · Medium LSH sweep  /  IVF sweep

Original artwork labels and printed data (axis tick marks omitted):

```text
Correct track (%) on held-out Medium clips
Exhaustive
LSH (14 bits × 32 tables), 3 probes
Exh.	LSH	clips
Standard effects
low-pass	98.9	98.6	728
high-pass	98.9	98.6	812
pitch shift	98.5	97.7	746
echo	98.5	98.1	739
time stretch	98.4	98.1	686
reverb	98.4	98.1	748
band-pass	98.3	97.6	749
time stretch + pitch shift	97.8	94.8	686
noise	96.6	95.4	800
reverb + noise	96.6	95.4	764
TikTok-like effects
MP3 compression	98.6	98.4	2,486
voice-over	97.3	96.0	2,420
sped up	97.3	93.8	2,051
all three combined	79.2	66.8	2,035
```

# Figure A2 in v3

Original page 5 · Revised Figure A2, page 5 · Redrawn artwork

Both versions show the Small CPU development sweep and held-out accuracies. The revised labels identify the chosen LSH configuration and the exhaustive baseline.

**Uploaded v3 · Figure A2**

Uploaded main_v3.pdf, page 5, Figure A2 (full artwork)
<!-- PDF artwork bounds, points from lower left: 62.36 228.32 532.93 415.40 -->

**Revised report · Figure A2**

[Open the complete revised Figure A2](../fma-appendix/figures/small-cpu-sweep.pdf)

### Caption and explanatory note

Figure A2. <del>Our</del> CPU LSH <ins>selection</ins> on <del>FMA Small (35,292 windows of 7,989 tracks, an earlier head), without extra probes. (a) Each line joins 8, 16 and 32 tables. The ring marks the chosen setting: the one that scores</del> <ins>Small. We chose</ins> the fewest <del>windows while staying</del> <ins>comparisons</ins> within <del>2</del> <ins>two accuracy</ins> points of <del>exhaustive search. (b) That setting on</del> <ins>exact search (10 bits, 32 tables, no extra probes). Testing used</ins> 1,493 standard <del>clips,</del> <ins>and</ins> 1,842 TikTok-like <del>clips and the</del> <ins>clips, including</ins> 413 <del>of those</del> with all three effects. <ins>The earlier head indexed 35,292 windows from 7,989 tracks.</ins>

Revised source notes · CPU LSH notebook

Original artwork labels and printed data (axis tick marks omitted):

```text
a  Development sweep (507 clips)
Development top-1 (%)
Median CPU time per query (ms)
8 bits
10 bits
12 bits
Exhaustive
Chosen
b  Held-out clips
Exhaustive
LSH (10 bits × 32 tables)
Correct track (%)
Standard	97.1	98.4
TikTok-like	85.7	89.8
All three combined	56.7	64.6
```

# Genre coverage in the revised appendix

Figure A8 · Revised page 10 · Added since v3

The final drawing uses a fixed print width and leaves room on the left for the panel labels. It compares track, clip and song shares across the four panels. The five-page upload contains no genre-share figure.

**Revised report · Figure A8**

[Open the complete revised Figure A8](../fma-appendix/figures/genre-support.pdf)

<ins>Figure A8. Genre shares in the Medium catalogue and test panels. Shares use 24,970 searchable tracks, 7,458 standard clips, 8,992 TikTok-like clips and 512 present songs from a separate rejection test. Rock and Electronic together account for 3,993 standard and 4,766 TikTok-like clips.</ins>

Revised source notes · catalogue genres  /  missing-song test  /  genre counts

### Figure A4 · Spherical IVF selection on Medium

Added since v3 · Revised page 6. The final explanatory note follows in full.

<ins>Probing 16 of 256 spherical k-means lists gave the fastest of nine settings within 0.5 percentage points of exact search on the development clips (right). The left panel compares held-out accuracy. Initialisation used k-means++ on CPU and a seeded sample on GPU. IVF searched about 6,852 of 110,320 windows per query (6.2%). Beyond the shared fingerprints, IVF used 0.70 MB of index storage and accuracy-first LSH used 29.16 MB.</ins>

Revised source notes · Dhillon and Modha (2001), spherical clustering  /  IVF sweep

### Figure A6 · Correct titles and false accepts under exact search

Added since v3 · Revised page 7. The final explanatory note follows in full.

<ins>Each row covers 1,024 present and 1,024 absent test clips (512 songs per side), with a 1% development false-accept target. On Medium, using the gap between the two best distinct tracks gained 193 correct titles and seven false accepts. On Large, refitting cut false accepts from 23 to eight and correct titles from 691 to 336. Of ten Large exact-search development false accepts, four had identical samples under another track ID when decoded to 4 kHz mono for comparison. The count scales differ between panels.</ins>

Revised source notes · Medium decisions  /  Large decisions  /  audio checks on ten false accepts

### Figure A7 · Excerpt and full-song accuracy by synthetic condition

Added since v3 · Revised page 9. The final explanatory note follows in full.

<ins>Each cell covers 36 ten-second clips from 12 songs, with three passages per song inside or outside the indexed excerpt. Both indexes used identical waveforms across 13 conditions and the same frozen 2% development rule. Outside the excerpt, extending the index raised clean recognition from 14/36 to 36/36. With faster playback and crowd noise 5 dB louder than the music, the extended index identified only two of the 36 clips.</ins>

Revised source notes · full-song study

# Additional appendix exhibits

The original appendix ends after Figures A1 and A2. The inventory below gives the final titles and page numbers. Figure A8 is the genre-share addition with the revised label spacing; its artwork and caption appear in the preceding section. A3 carries the original catalogue comparison. The other entries have no counterpart in the five-page upload.

| Revised exhibit | Page | Title |
| --- | --- | --- |
| Figure A3 | 6 | Identification and lookup time as the catalogue grows |
| Figure A4 | 6 | Spherical IVF selection on Medium |
| Figure A5 | 7 | DBSCAN links among wrong titles on Medium |
| Figure A6 | 7 | Correct titles and false accepts under exact search |
| Table A1 | 8 | Candidate retrieval, title decisions and latency on Large |
| Table A2 | 8 | Paired controls for retrieval and rejection |
| Figure A7 | 9 | Excerpt and full-song accuracy by synthetic condition |
| Table A3 | 9 | Paired title decisions after extending 12 reference songs |
| Figure A8 | 10 | Genre shares in the Medium catalogue and test panels |
| Table A4 | 10 | Correct titles by genre and catalogue size |
| Table A5 | 11 | CPU IVF replay on released fingerprints |
| Table A6 | 11 | GPU encoder precision on 64 Medium windows |
| Figure A9 | 12 | Identical excerpt audio and examples of linked tracks |
| Table A7 | 12 | Winner and runner-up agreement on Medium |
| Figure A10 | 13 | Accuracy-first and speed-first LSH on Medium |
| Figure A11 | 13 | Title changes under three-window voting |
| Figure A12 | 14 | Five-candidate verification across rejection targets |
| Figure A13 | 14 | Acoustic recovery of LSH misses and paired latency |
| Figure A14 | 15 | Score-only rejection on Medium |
| Figure A15 | 15 | Paired effect of the runner-up rule on Medium |

### Comparison basis

The baseline is the visible five-page main_v3.pdf, including its page-4 credit and AI-disclosure text and both page-5 figures. The comparison uses the revised main text, exhibit captions and artwork from the accompanying report source. The original source PDF SHA-256 is fc4ebe94e7794f9f5def64c45117b110d921c8c413da981f550655cdd6342e14.

### References and source files

The revised edition ends on page 16 with a bibliography and a guide to files in the source bundle. Per-page source notes and the new table and exhibit titles change the presentation independently of the reported measurements.

Original artwork crops in the PDF review are taken directly from the uploaded PDF. In this Markdown, the page and figure identify the same originals. The revised artwork links resolve from the evidence folder in the source package.
