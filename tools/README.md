# Tools for the Vesuvius ink-detection pipeline

Small, self-contained CLIs that sit next to the official
[`ScrollPrize/villa`](https://github.com/ScrollPrize/villa) `koine_machines`
pipeline. Nothing here forks or patches it — each tool produces or consumes an
artifact the pipeline already understands.

**Start here:** you have a segment (a surface volume plus its label pyramids) and a checkpoint.
`make_validation_mask.py` carves a held-out region out of the segment, `eval_validation.py`
scores a prediction inside it, and `sweep_checkpoints.py` does that for every checkpoint of a
run. Everything else below is a variation on those three.

### Look at a prediction

| Tool | What it's for |
|---|---|
| [`ink_viz.py`](ink_viz.py) | Turn a prediction TIFF into images you can actually read |
| [`segment_ink.py`](segment_ink.py) | Run an ink model on one tifxyz segment and store the map as an `ink_*` surface channel for VC3D's object store (v2), or, with `--target legacy-json`, as the records VC3D builds up to 2026-10-28 list (see docs/32) |
| [`ink_sdk_channel.py`](ink_sdk_channel.py) | Take [ink-sdk](https://github.com/LimeGS/ink-sdk) run folders (one model, or a whole battery) and store each map as an `ink_<profile>` surface channel on the segment's point grid. Undoes ink-sdk's `--auto-crop` offset, umbilicus transpose/flips, 4× pooling and ROI from its receipts; refuses what it cannot place exactly. Uses the renderer's crop rectangle when the receipt records it (`canvas_rect`, [LimeGS/ink-sdk#44](https://github.com/LimeGS/ink-sdk/pull/44)) and refuses if it differs from its own recomputation; older receipts fall back to the recomputation. Checked on PHerc0841 w00 against the renderer's own printed crop and a real ink-sdk mesh + CT run |
| [`ink_side_check.py`](ink_side_check.py) | Score both depth directions of [ink-sdk](https://github.com/LimeGS/ink-sdk) runs against the open human ink labels (AUC with block-bootstrap intervals, which map the receipt calls primary, which map spreads more), and draw the before/after figures of [docs/38](../docs/38_ink_side_per_input.md) |
| [`check_segment_ink_alignment.py`](check_segment_ink_alignment.py) | Check that such a map lands on the same pixels as the team's catalog map for that segment (flips and shifted maps as controls) |

### Hold something out, and score against it

| Tool | What it's for |
|---|---|
| [`make_validation_mask.py`](make_validation_mask.py) | Carve a reproducible held-out validation region out of a segment |
| [`eval_validation.py`](eval_validation.py) | Score a prediction inside that region (F1/IoU/balanced acc, DRD, pseudo-F-measure) |
| [`sweep_checkpoints.py`](sweep_checkpoints.py) | Score every checkpoint of a run and plot the curve |
| [`run_cv_folds.py`](run_cv_folds.py) | Run the whole k-fold protocol unattended and report the spread |
| [`audit_holdout_masks.py`](audit_holdout_masks.py) | Ask whether a corpus's own held-out masks are really held out |

### Ask where the ink is in depth

| Tool | What it's for |
|---|---|
| [`depth_profile.py`](depth_profile.py) | Ask a trained model *where along z* it takes its ink evidence |
| [`depth_contrast.py`](depth_contrast.py) | Ask the raw CT the same question, with no model in the loop |
| [`make_3d_labels.py`](make_3d_labels.py) | Turn the one-plane ink annotation into a measured 3D label |
| [`make_label_version.py`](make_label_version.py) | Package a band as a label *version* the pipeline already knows how to load |
| [`export_depth_anchors.py`](export_depth_anchors.py) | Hand the measured band to someone else's independent scan |

### Cross-scroll generalisation

| Tool | What it's for |
|---|---|
| [`make_ink9um_config.py`](make_ink9um_config.py) | Turn the released recipe into a leave-one-scroll-out probe |
| [`tent_adapt.py`](tent_adapt.py) | Adapt to a scroll you have no labels for (entropy minimisation) |
| [`make_pseudo_labels.py`](make_pseudo_labels.py) | Turn a model's own predictions into a label tree |
| [`score_pseudo_labels.py`](score_pseudo_labels.py) | Ask how well those pseudo-labels agree with the truth they stand in for |
| [`run_pseudo_ranking.py`](run_pseudo_ranking.py) | Score one prediction with both yardsticks, to see if they rank alike |
| [`summarise_pseudo_ranking.py`](summarise_pseudo_ranking.py) | Apply that study's pre-registered rule, and refuse a verdict on a partial matrix |
| [`score_label_free_threshold.py`](score_label_free_threshold.py) | Choose a binarization threshold for a scroll with no labels, and price each rule against the oracle |
| [`borrow_threshold.py`](borrow_threshold.py) | Use it: calibrate a model's threshold on scrolls you can score (with a check of what borrowing costs), then binarize a prediction of an unlabelled scroll |
| [`run_other_recipes_threshold.py`](run_other_recipes_threshold.py) | The same rules on public checkpoints trained with other labels (docs/29) |
| [`convert_thirdparty_ckpts.py`](convert_thirdparty_ckpts.py) | Re-save third-party checkpoints without unpickling them (`weights_only` / safetensors) |
| [`check_dinovol_ink_labels.py`](check_dinovol_ink_labels.py) | List which open-data ink labels a dinovol checkpoint saw in pretraining (its loader's rule, replayed on `metadata.json`), before calling a test segment held out ([640k report](../runs/dinovol_ink_labels/teacher_step_640000.json)) |
| [`fiber9_check.py`](fiber9_check.py) | Read the same papyrus surface at 9.362 µm and 2.399 µm through a segment's two meshes, and score 9 µm fiber maps against a 2.4 µm one |

### How much annotation, and where

| Tool | What it's for |
|---|---|
| [`make_label_budget.py`](make_label_budget.py) | How much of this segment do you have to annotate? |
| [`score_annotation_candidates.py`](score_annotation_candidates.py) | Choose *where* to annotate, using no labels |
| [`summarise_annotation_targeting.py`](summarise_annotation_targeting.py) | Apply the decision rule that was fixed before the arms ran |

### Look at the data itself

| Tool | What it's for |
|---|---|
| [`spectrum_match.py`](spectrum_match.py) | What does this volume look like at each spatial frequency? |
| [`measure_representation_noise.py`](measure_representation_noise.py) | Is the aligned advantage a noise advantage? (it is not) |
| [`check_pyramid_pooling.py`](check_pyramid_pooling.py) | Is this pyramid averaged or decimated? |
| [`float_rank_check.py`](float_rank_check.py) | Did the model change, or only the scale it is written on? |

### Run things unattended, and keep track

| Tool | What it's for |
|---|---|
| [`run_annotation_targeting.py`](run_annotation_targeting.py) | Drive the annotation-targeting arms, retrying what this machine breaks |
| [`run_blur_exposure.py`](run_blur_exposure.py) | Drive the blur-exposure arm, waiting for memory before each attempt |
| [`upstream_sweep.py`](upstream_sweep.py) | Has anything moved on the upstream threads we are in? |

## Run them

They need `numpy`, `tifffile`, `Pillow` (+ `zarr`/`numcodecs`, and `scipy`/`opencv`
for the image metrics). All are in the ink-detection `uv` environment, so the
simplest way is to borrow it with `--project` — unlike `--directory`, it leaves
the working directory alone, so relative paths still resolve from the repo root:

```bash
uv run --project external/villa/ink-detection python tools/<tool>.py ...
```

(Or `pip install numpy tifffile pillow zarr numcodecs scipy opencv-contrib-python-headless`
and run with any Python ≥3.9.)

---

# `ink_viz` — read your ink predictions

The inference step emits one large, tiled, uint8 TIFF (`32249 × 51380`, ~700 MB)
of raw ink probability. It's too big for a normal viewer, and most of its range
sits near zero — so a naive open looks **blank** even when the letters are there.

| Command | What it does |
|---------|--------------|
| `stats PRED.tif` | min/max/mean, non-zero %, strong-ink %, percentiles — is there signal? |
| `preview PRED.tif` | auto-contrast, downscaled grayscale preview of the ink map |
| `surface SEG.zarr` | grayscale preview of the raw CT surface (the "before") |
| `overlay PRED.tif SEG.zarr` | ink rendered as a colored glow over the raw papyrus (the "after") |

```bash
# Quick quality check
ink_viz stats predictions/w00_20231016151002.tif

# Grayscale reading preview (dark background, bright ink)
ink_viz preview predictions/w00_20231016151002.tif -o preview.png

# The money shot: ink over papyrus
ink_viz overlay predictions/w00_20231016151002.tif \
    data/.../w00_20231016151002.zarr \
    -o overlay.png --color inferno --threshold 90
```

**Useful options** — `preview`: `--downsample N` (default 16), `--clip LO HI`
percentile stretch (default `1 99.5`), `--invert`. `surface`/`overlay`:
`--level L` (0 = full res; **4 ≈ 16×** is a good on-screen size),
`--z-reduce {mean,max,mid}`. `overlay`: `--color {inferno,hot,cyan,lime,magenta}`,
`--threshold 0..255`, `--gamma`, `--opacity`, `--bg-gain`.

**Why a full read (not `aszarr`)** — `tifffile.imread(path, aszarr=True)` raises
`ValueError: zarr 2.x < 3 is not supported` because the ink-detection env pins
zarr 2.x. `ink_viz` uses a plain `tifffile.imread` instead.

---

# The validation harness

The tutorial trains with **no held-out data at all** — the published segments
ship no `_validation_mask`, so `val_every` iterates over an empty set and the
metrics in `koine_machines/evaluation/metrics/` never run. These three tools fix
that without touching the pipeline. Full write-up:
[`docs/09_validation_harness.md`](../docs/09_validation_harness.md).

```bash
# 1. hold out whole annotated regions (deterministic; matches segment ink density)
python tools/make_validation_mask.py SEGMENT_DIR --preview split.png

# 2. convert it with the pipeline's own converter
python -m koine_machines.preprocessing.create_label_zarrs SEGMENT_DIR

# 3. train -- validation now actually runs (use --directory here, not --project,
#    so out_dir lands next to the pipeline; and train into a FRESH out_dir:
#    the patch cache is keyed by asset paths, not contents)
python -m koine_machines.training.train configs/ink_tutorial_val.json

# 4. score a prediction inside the held-out regions
python tools/eval_validation.py PRED.tif SEGMENT_DIR --preview scored.png

# 5. or score every checkpoint at once
python tools/sweep_checkpoints.py RUN_DIR SEGMENT_DIR
```

### `make_validation_mask.py`

Supervision on these segments is **15 disconnected regions** (boxes around
annotated letters), not a continuous ribbon — so this splits by *region*, never
by pixel. A rectangular band would cut letters in half and train on one stroke
while scoring the one next to it. Regions closer to each other than one patch
are merged into an indivisible group first; the held-out subset is then chosen
by exhaustive search for the best match to the segment's ink density. No RNG.
Writes a tiled `_validation_mask.tif` plus a `.json` spec of the split.

`--fraction 0.2` · `--folds K --fold I` (area-balanced k-fold instead) ·
`--min-gap 256` (merge threshold, full-res px) · `--level 3` (planning level) ·
`--dry-run` · `--preview PNG` · `--force`

### `eval_validation.py`

Scores a prediction TIFF inside the held-out regions: a full uint8 threshold
sweep (via cumulative histograms, so the whole curve costs one pass), confusion
metrics at the best-F1 threshold, DRD + pseudo-F-measure through the repo's own
metric classes, and a **per-region breakdown** — with only a few held-out
regions, one average hides which letters actually failed.

`--threshold T` · `--json OUT` · `--preview PNG` (green = hit, red = false
positive, blue = miss) · `--no-image-metrics` (skip the slow part)

### `sweep_checkpoints.py`

Runs each `ckpt_*.pth` through inference restricted to the band — `infer
--mask-path` skips every block outside it, so a checkpoint costs a fraction of a
full-segment pass — then scores it. Emits `summary.csv` and a `curve.png` drawn
with Pillow (no matplotlib needed).

`--every N` · `--batch-size N` · `--compile` (off by default: torch.compile needs
Triton, which has no native Windows build) · `--keep-going` · `--no-image-metrics` ·
`--z-window START:STOP` · `--out-dir DIR`

**Scoring a depth-target run needs `--z-window`.** A model trained with
`flat_depth_targets` predicts a volume, and inference collapses it to a surface
map by taking a max down z. Outside the supervised column the loss never
constrained anything, so ink and background both saturate there and that max
reports the noise instead of the letters — measured at F1 **0.53 vs 0.80** on
the same checkpoint. Pass the column the labels supervised (`16:48` for the
default `--supervision-half-depth 16`). Re-scoring an old run wants `--out-dir`
too: existing `val_*.tif` predictions are reused as-is, so a fresh directory is
what makes the new reduction actually take effect.

### `run_cv_folds.py`

One held-out split is a handful of letters, and per-region F1 moves by ~0.07 on
its own — so a single number can't settle "did this help?". This driver runs the
protocol unattended: per fold it rebuilds the mask, reconverts the zarr,
retrains into a fresh `out_dir`, sweeps the checkpoints, and at the end reports
the spread across folds and restores the single-split mask.

```bash
python tools/run_cv_folds.py SEGMENT_DIR --folds 3
```

`--folds K` · `--only-fold I` · `--prefix NAME` · `--sweep-every N` ·
`--config PATH` · `--label-version vN` · `--z-window START:STOP` · `--skip-restore`

With `--label-version`, each fold's held-out split is re-extruded into that
version's own validation mask before training — the labels are written once by
`make_label_version.py`, only the split moves. Depth-target arms also want
`--z-window`, which is handed to the sweep; without it the fold scores measure
the unsupervised slices (see above).

Budget training-time × K — about 1.7 h per fold for the tutorial config on an
RTX 5090, so 3 folds is an overnight job.

---

# `depth_profile` — where along z does the model read the ink?

Ink labels on these segments are drawn in 2D and stored on a single z plane of
65 — depth is manufactured downstream, by projecting that plane along the
surface normal with a constant thickness
([villa #192](https://github.com/ScrollPrize/villa/issues/192)).
A model trained on them can score well while keying on surface texture instead
of ink, and nothing in the pipeline says which it is doing. This asks the model,
by perturbing the input volume it is given:

| variant | what it does | reads as |
|---|---|---|
| `occlude` | blanks a band of z slices | how far the ink response falls = **necessity** |
| `window` | blanks everything *except* a band | how much response survives = **sufficiency** |

Both are measured on ink-labeled pixels **and** on the labeled background inside
the same supervision mask. That control is the point: blanking slices moves the
model's output on its own, so only the ink-minus-background separation is
evidence about ink.

```bash
python tools/depth_profile.py SEGMENT_DIR RUN_DIR/ckpt_020000.pth
python tools/depth_profile.py SEGMENT_DIR CKPT --mask validation_mask --limit-blocks 8
```

Outputs `depth_profile.{json,csv}`, `depth_curve.png`, and two per-region depth
maps — `depth_map_occlusion.png` (the band each ink pixel needs most; measured
against that pixel's own unperturbed logit) and `depth_map_window.png` (the band
that alone scores it highest).

Blanking fills with `0.0` **after** the per-patch robust normalization, which is
that patch's median — so a blanked slice leaks nothing about what it replaced.
Reading, normalization and z-window selection are imported from
`koine_machines.inference.infer`, so the volume profiled is the volume the model
sees at inference time.

`--mask {supervision_mask,validation_mask}` · `--occlude-width 4` ·
`--window-width 8 --window-stride 4` · `--batch-size N` (variants per forward) ·
`--min-ink-pixels N` (blocks with no ink are skipped; the background control
then rides on the same blocks as the ink) · `--limit-blocks N` ·
`--no-depth-map` · `--depth-map-downsample N`

### `depth_contrast.py`

The profile above is a statement about a checkpoint trained against a depthless
label — circular by construction. This one is not: it averages the raw
(robust-normalized) CT intensity per z layer over ink pixels and over background
pixels, and reports the difference. No checkpoint, no torch, no GPU.

```bash
python tools/depth_contrast.py SEGMENT_DIR
```

`--mask {supervision_mask,validation_mask}` · `--block 256` · `--limit-blocks N` ·
`--min-ink-pixels N` · `--raw` (skip normalization, average uint8 instead)

Emits `depth_contrast.{json,csv,png}`; the plot's second panel draws one gray
line per annotated region over the segment-wide average, which is where the
interesting disagreement shows up.

**Two things not to over-read.** A window's *absolute* logit is not comparable
to the baseline — blanking 56 of 64 slices is far off the training distribution,
and the background response rises with it. And with `z_projection_mode: max` the
curve carries a sawtooth from the network's z-pooling grid, so read the trend
and the ink-vs-background gap, not individual points. Full write-up:
[`docs/10_depth_localization.md`](../docs/10_depth_localization.md).

### `make_3d_labels.py`

Uses the occlusion measurement to give the annotated area a band — a center and
a half-width along z — and writes it out as a real 3D label on the surface
volume's own grid. Depth is estimated per 64 px cell (centroid of the cell's
occlusion profile), then median-filtered across cells and bilinearly sampled
back to full resolution, so the band is continuous across block boundaries.

```bash
python tools/make_3d_labels.py SEGMENT_DIR RUN_DIR/ckpt_020000.pth
python tools/make_3d_labels.py SEGMENT_DIR CKPT --limit-blocks 12 --dry-run
```

| output | what it is |
|---|---|
| `<seg>_inklabels3d.zarr` | the 3D label: OME-Zarr pyramid, same grid, chunks and compressor as `_inklabels.zarr` |
| `<seg>_inkdepth.zarr` | `center` and `half_width` per pixel (2D float32, NaN outside the annotation) — the compact form for a pipeline that projects along normals and wants a measured thickness instead of a constant |
| `<seg>_inklabels3d.json` | parameters, per-region medians, coverage, thickness histogram |
| `<seg>_inklabels3d_qc.png` | a y–z cross section per region: the CT with the band drawn on it |

A pixel the annotator did not call ink never becomes ink — the tool only narrows
the label in depth. Cells whose profile is too flat to localize fall back to
their region's median band rather than inventing one; the run prints the peak and
prominence distributions so `--min-response` / `--min-prominence` can be set from
data instead of guessed, and a per-region center **spread** so you can see how
much the depth surface actually moves inside one letter.

`--cell 64` · `--regularize 3` (median filter, in cells) · `--min-cell-ink 64` ·
`--estimator centroid|peak` · `--occlude-width 4` · `--half-width-fraction 0.5` ·
`--min-half-width 2 --max-half-width 16` · `--min-response 0.2 --min-prominence 1.5` ·
`--batch-size N` · `--limit-blocks N` · `--dry-run` · `--force`

Two estimators that did **not** survive QC on this segment, kept in the docs so
nobody repeats them: per-pixel depth (±12 voxels between neighbouring patches of
one stroke) and per-cell argmax (±17 voxels inside a region, two regions 28
apart). `--estimator peak` still exposes the second if you want to see it.

Full write-up, including what the first two estimators got wrong:
[`docs/11_measured_3d_labels.md`](../docs/11_measured_3d_labels.md).

### `make_label_version.py`

Packages a band as a **label version** — the `_v2`, `_v3`, … assets villa's
`Segment.discover_labels` already understands — so an experiment can switch
labels with `"label_version": "v4"` in the config and leave the published `v1`
data untouched.

```bash
python tools/make_label_version.py SEGMENT_DIR --version 2 --band plane
python tools/make_label_version.py SEGMENT_DIR --version 3 --band constant
python tools/make_label_version.py SEGMENT_DIR --version 4 --band measured
```

| band | what it says about depth | role |
|---|---|---|
| `plane` | one voxel, at the annotated plane | today's assets, read literally |
| `constant` | a fixed band around the surface | `full_3d`'s model at this segment's measured thickness — the control |
| `measured` | the per-pixel band from `_inkdepth.zarr` | the claim under test |

Each version writes `_inklabels_vN.zarr`, `_supervision_mask_vN.zarr`,
`_validation_mask_vN.zarr` and a `_labels_vN.json` report, about 10 minutes per
version on this segment.

All bands share one supervision geometry: a column of ±`--supervision-half-depth`
voxels (16 by default) around the annotated plane. That column is what makes the
bands distinguishable — everything inside it that is not ink is a negative. The
validation mask is extruded through the same column on purpose: the trainer drops
held-out voxels from training supervision voxel by voxel, so a plane-only mask
would leak every off-plane voxel of the held-out letters.

`--supervision-half-depth 16` · `--center` / `--half-width` (default: the segment
medians from `_inklabels3d.json`) · `--dry-run` · `--force`

Training on these needs `"flat_depth_targets": true`, which stops the flat loss
from collapsing z. Write-up:
[`docs/12_depth_training.md`](../docs/12_depth_training.md).

## `audit_holdout_masks.py` — is this held-out split actually held out?

A held-out split measures generalisation only if its pixels sit far enough from
the training pixels that the model cannot have learned them. At a 128 px
training patch, held-out pixels a few tens of pixels away were inside patches
the model saw. This tool reports, for a segment that already ships a
`_validation_mask`, how many annotated regions contain both held-out and
training pixels and how the distance from held-out pixels to the nearest
supervised pixel is distributed.

Pass `--prediction` and `--control` to measure whether that adjacency pays: the
first from a model trained on the segment, the second from one that never saw
it. Raw per-stratum scores are not comparable — strata differ in ink density —
so what the tool reports is how much the trained model's advantage over the
control grows as held-out pixels get closer to training ones.

```bash
python tools/audit_holdout_masks.py <segment_dir>     --prediction preds/<seg>_trained.tif --control preds/<seg>_never_saw_it.tif
```

`--patch 128` · `--edges 0 64 128 256` · `--json <report>`

## `make_label_budget.py` — how much of this segment do you have to annotate?

Fine-tuning on one annotated segment closes most of the cross-scroll gap, which
raises the question of how much of that segment's annotation is doing the work.
This writes label trees holding a *nested* subset of the annotated regions —
25% of the annotation is a subset of the 50% — so a curve across them reads as
"what does the next region buy me" rather than as a comparison of unrelated
annotation sets. Regions are kept whole and near neighbours stay together, for
the same reason `make_validation_mask.py` does it.

Both the supervision mask and the ink labels are zeroed outside the kept
regions, so no downstream reader can pick up ink the arm is not entitled to see.

```bash
python tools/make_label_budget.py <segment_dir>     --out-root data/ink_9um/labels/labelbudget --keep 0.5 0.25 0.125 --level 0
```

`--level 0` · `--min-gap 256` · `--dry-run`

## `spectrum_match.py` — what does this volume look like at each spatial frequency?

Per-patch robust normalisation and InstanceNorm between them remove brightness
and contrast, so those cannot explain a cross-scroll gap. What survives is how
much of the signal sits at each spatial frequency — the blur and noise left by
how a volume was acquired and rendered. `estimate` averages the radial power
profile of windowed patches; `compare` puts two profiles side by side and
derives the filter that would carry one onto the other.

Profiles are shape-normalised (each patch divided by its own power, DC
excluded), so the measurement is invariant to exactly what the model already
removes.

```bash
python tools/spectrum_match.py estimate <volume.zarr> --out profile.json
python tools/spectrum_match.py compare <source.json> <target.json> --out filter.json
```

`--patches 256` · `--patch 128` · `--z` · `--min-valid 0.95` · `--seed`
· `--max-gain 4` · `--floor 1e-4`

## `tent_adapt.py` — adapt to a scroll you have no labels for

Test-time entropy minimisation, the one adaptation the architecture leaves room
for: it has 64 normalisation layers and **no running statistics**, so AdaBN has
nothing to recompute and only the 27,712 affine parameters (0.080% of the model)
can move. Everything else is frozen, and the objective is the mean binary
entropy of the same z-reduced surface that gets scored.

It opens the target's **images only**. Patches come from the non-overlapping
128px grid wherever at least half the patch footprint is non-empty in one
mid-depth plane; no supervision mask, label or annotated area is read. Output
checkpoints are in the trainer's own format, so `infer` consumes them unchanged.

```bash
python tools/tent_adapt.py runs/<loso-arm>/ckpt_020000.pth runs/<out>   --volumes data/.../seg1.zarr data/.../seg2.zarr   --steps 1600 --save-at 50 100 200 400 800 1600 --lr 1e-4 --batch-size 16   --seed 42 --block-cache runs/<out>_blocks
```

Entropy minimisation degenerates if it runs to convergence, so the trajectory —
entropy, mean probability, and the fraction of the batch above 0.5 — is written
to `tent_trajectory.json` at every step. Watch the third column: when it pins at
0 the model has stopped disagreeing with itself, which is the collapse, not a
result.

`--min-occupancy 0.5` · `--workers` · `--grad-clip` · `--code-root`

## `make_pseudo_labels.py` — turn predictions into a label tree

The other half of the same question: does training on the model's own confident
pixels help? This writes `<seg>_inklabels.zarr` and `<seg>_supervision_mask.zarr`
in the corpus's own contract — one filled channel at the reference tree's
`annotation_center_channel`, same shape, chunking and compressor — so the
released recipe trains on them with no code change.

Positive where p >= centre+margin, negative where p <= centre-margin, the middle
left unsupervised, all of it restricted to the render's valid area. The target's
real annotation is never opened.

```bash
python tools/make_pseudo_labels.py <prediction.tif> data/.../pseudo_s42   --segment phercparis4-w01   --volume data/.../aligned9/phercparis4-w01.zarr   --reference data/.../labels/aligned.../phercparis4-w01
```

`--probe` reports the distribution and writes nothing — run it first. On an
unseen scroll the answer can be that there is no confident set at all: the
leave-Paris4-out model's whole output range over 1.3 billion sheet pixels is
0.17 to 0.89, so a 0.9/0.1 rule selects zero pixels of either class.

`--center 0.5` · `--margin 0.1`

## `check_pyramid_pooling.py` — is this pyramid averaged or decimated?

It matters whenever a recipe reads a pyramid level instead of level 0. If each
level is a 2x2 mean, one pixel of level 2 is the average of 16 acquired pixels;
if the levels are decimated, it is one acquired pixel with a different name.

Reads a few small windows straight from the published zarr over anonymous https
and compares each level against the level below it under both models. Also
records whether the pyramid touches z, which decides whether a downstream z pool
is an independent second averaging.

```bash
python tools/check_pyramid_pooling.py <volume.zarr or URL> --out report.json
```

`--windows 3` · `--size 64` · `--planes` · `--pairs 1 2`

A mean-built pyramid reproduces **byte-exactly** once the per-level rounding is
modelled as round-half-up: max absolute difference 0, against tens of grey levels
for decimation. The residual against the *unrounded* mean is reported alongside
and is 0.50 by construction — reading only that number is what made the first
version of this check look approximate when the pyramid is exact. The declared
`multiscales[0].metadata.downsampling_method` is read and reported too. S3 drops
connections mid-read, so every read and every level open retries with backoff.

## `float_rank_check.py` — did the model change, or only the scale it is written on?

Every score here comes from a uint8 TIFF, so an adaptation that squashes its
output into a handful of grey levels can lose F1 without having changed how it
ranks pixels. This re-runs a checkpoint in float over the annotated area and
reports **AUC** (rank-only, immune to any rescaling), **best F1 in float**, and
**best F1 after uint8 quantisation**. A gap between the last two is the write; a
drop in the first is the model.

```bash
python tools/float_rank_check.py <volume.zarr> <label-dir> --segment <name>   --checkpoints base.pth adapted.pth --names base adapted --out report.json
```

Inference is a single non-overlapping pass, not the blended one `infer` performs,
so absolute numbers sit slightly below the matrices — the comparison between
checkpoints under identical conditions is the point. It answered the question for
arm B: float and uint8 agreed to 0.001, and the AUC had fallen from 0.66 to 0.48.

`--batch-size 8` · `--max-blocks` · `--code-root`

---

## `upstream_sweep.py` — has anything moved upstream?

Reads every thread this repository is involved in — our pull requests and issues, plus the
ones we were invited into — and prints one status line each, followed by only the comments and
reviews from **other people** since a cutoff. It answers "is anything waiting on us?" in one
command instead of thirteen browser tabs.

```bash
python tools/upstream_sweep.py --hours 48
```

It uses the `gh` CLI when that is installed and logged in, which raises the API budget from 60
requests an hour to 5,000; without it the unauthenticated path still works, but one sweep costs
30–40 of the hour's 60 calls. The header line says which one ran and how much budget is left.
`--no-gh` forces the unauthenticated path.

**Edited comments are reported as well as new ones.** Filtering on creation time alone misses a
comment revised in place, which is exactly what happened on villa #1547: the thread's
`updated_at` moved, the sweep found nothing, and the author had edited an older comment rather
than adding one. Those now appear as `comment EDITED (posted <date>)` at the time of the edit.

**Hugging Face threads too.** The discussions and model-card PRs this repository opened on
Hugging Face (`HF_THREADS`) are read through the public Hub API, no token needed, and other
people's events after the cutoff are listed with the GitHub ones.

**Watched files.** Every villa commit after the cutoff that touches a file in `WATCH_FILES` (the
prize eligibility list and the prizes page) is listed too, since a scroll added to the prize list
or a rule change arrives as a commit, not as a comment on any thread.

`--since 2026-08-31T12:00:00Z` · `--hours` · `--no-gh`

## `score_pseudo_labels.py` — how good is the yardstick?

Stage 1 of [docs/24](../docs/24_pseudo_label_validation.md). Scores a pseudo-label tree against
the annotation that was withheld from the run which consumed it, so that a validation score
computed on pseudo-labels can be read for what it is: agreement with an object of some measured
quality.

```bash
uv run --project external/villa/ink-detection python tools/score_pseudo_labels.py     data/ink_9um/labels/pseudo1667D_s42     data/ink_9um/labels/aligned-scrollprizeorg-21slices     --out runs/ink9um_scorecard/pseudo_quality_1667_s42.json
```

Agreement is computed **only where both supervision masks are defined** — pseudo-labels have an
opinion where the base model was confident, annotations exist where somebody annotated — and the
size and positive rate of that intersection are reported beside the score, because agreement
over a differently shaped support is a different quantity. Every segment is also given its
trivial all-positive floor `2p/(1+p)`, which is how every number in this project is read.

On the ink_9um corpus this returns F1 0.40–0.46 against floors of 0.27–0.49: **11 of 24 cells do
not beat marking every pixel as ink.** No GPU.

## `make_ink9um_config.py` — turn the released recipe into a generalisation probe

The released recipe (villa `configs/aligned21_hybrid_3d2d.json`, plus the sampling contract in
`aligned21_fixed_scroll_prior.json`) trains on all 29 representations across four scrolls, so
every annotated pixel of every segment is training data and there is nothing left to score on.
Dropping a scroll turns the same recipe into a probe: nothing on the held-out scroll is ever
seen, which makes its **whole supervision mask** honest held-out ground truth for
`eval_validation.py --region-kind supervision_mask`.

```bash
python tools/make_ink9um_config.py --exclude-scroll Paris4 --out configs/ink9um_no_paris4.json
python tools/make_ink9um_config.py --exclude-segment pherc0139-w035 pherc0139-w039 \
    --out configs/ink9um_segloso.json
```

Removing scrolls leaves the per-batch scroll quotas summing to less than the batch, so they are
**renormalised** over the survivors; that arithmetic, not the exclusion, is the part worth
reading. This generated every arm behind [docs/15](../docs/15_loso_cross_scroll.md) and
[docs/18](../docs/18_uda_design.md), and it went upstream as villa
[#1608](https://github.com/ScrollPrize/villa/pull/1608).

⚠️ A quota that rounds to zero is rejected by the sampler, so a batch smaller than the number of
surviving scrolls has no valid configuration and the tool says so rather than emitting one.

## `score_annotation_candidates.py` — choose where to annotate, using no labels

Step one of [docs/20](../docs/20_annotation_targeting.md). Ranks candidate annotation subsets by
**the model's own disagreement**, so the choice can be made on a scroll nobody has labelled.

```bash
python tools/score_annotation_candidates.py --segment phercparis4-w00 \
    --predictions runs/.../seed42.tif runs/.../seed43.tif \
    --budget 0.207 --tolerance 0.03 --out runs/ink9um_scorecard/annotation_candidates.json
```

It rebuilds the segment's annotated regions and their groups exactly as `make_label_budget.py`
does — **regions closer than one training patch stay together**, because splitting them leaks
across the boundary — then takes the per-pixel disagreement `|p_a − p_b|` between two seeds of a
base model that never saw this scroll, averages it inside each group, and enumerates every
subset within the budget. **No GPU**: the predictions are already on disk.

## `summarise_annotation_targeting.py` — apply the rule that was fixed before the arms ran

```bash
python tools/summarise_annotation_targeting.py --out runs/ink9um_scorecard/annotarget_summary.json
```

Reads `annotarget_matrix.csv` and applies docs/20's pre-registered decision rule verbatim:
spread below 0.03 means the choice of regions did not change the result; at or above it, report
the ordering, and claim an *acquisition* effect only if `disagree-max` beats `disagree-min` in
**both** seeds by at least 0.03. **It refuses to render a verdict on an incomplete matrix**,
which is the point of writing the rule down first.

## `measure_representation_noise.py` — is the aligned advantage a noise advantage?

The calibration of [docs/21](../docs/21_snr_augmentation.md), and the reason that arm was never
run. For each segment present in both representations it estimates the noise proxy **the trainer
would see** — after the same robust-MAD normalisation, on the high-frequency residual — and
reports the extra noise an aligned patch would need to match a native one.

```bash
python tools/measure_representation_noise.py \
    --segments pherc0139-w035 pherc0139-w039 pherc0139-w040 pherc0139-w041 \
    --out runs/ink9um_scorecard/representation_noise.json
```

It answered **zero**, in all 24 cells: native is the *smoother* of the two, not the noisier, so
there was no noise to add and the hypothesis died before any GPU was spent.

## `run_annotation_targeting.py` · `run_blur_exposure.py` — unattended arm drivers

One command per pre-registered experiment: train each (arm, seed), score the held-out segments,
write the matrix.

```bash
python tools/run_annotation_targeting.py --phase all
python tools/run_annotation_targeting.py --phase score --only disagreemin
python tools/run_blur_exposure.py --phase all
```

Both **retry**, because on this machine training dies for reasons that have nothing to do with
the experiment: another process's CUDA worker (`CUDA error: resource already mapped`) and
Windows' commit limit (`WinError 1455`). `run_blur_exposure.py` additionally **waits for free
memory** before each attempt, which is what finally made that arm complete. Both stop a run once
the pre-registered checkpoint exists while leaving `num_iterations` at the recipe's value, so the
learning-rate schedule still matches the baseline being compared against.

## `run_pseudo_ranking.py` — do the two yardsticks rank the same checkpoints?

Stage 2 of [docs/24](../docs/24_pseudo_label_validation.md). Re-infers a set of checkpoints and
scores **each prediction twice** — once against the withheld annotation, once against the
pseudo-labels of the same segment — so that one inference serves both and any disagreement is
the yardstick rather than the model.

```bash
python tools/run_pseudo_ranking.py            # add --keep-predictions to keep the TIFFs
```

The two scorings run on different supports by construction, since pseudo-labels only have an
opinion where the base model was confident. That is not a flaw to correct: it is the situation
anyone validating without annotation is in. Both supports are recorded in the matrix.

## `summarise_pseudo_ranking.py` — the verdict, applied mechanically

```bash
python tools/summarise_pseudo_ranking.py
```

Reads `pseudo_rank_matrix.csv` and applies docs/24's rule as written: for each segment and seed,
let each yardstick pick its best step, and measure **what truth says you lost by taking pseudo's
pick**. Above 0.03 in both seeds is *disagree*; matching picks or under 0.03 is *agree*;
anything else is reported as **not captured**, because a split result is not a result.

**It refuses to render the verdict on an incomplete matrix.** A rule applied to whichever cells
happened to finish is a different rule from the one that was registered.

## `export_depth_anchors.py` — hand the measured band to someone else's scanner

Turns the per-pixel band in `<seg>_inkdepth.zarr` back into native resolution — one record per
measured 64 px cell — and attaches what an external depth-validation pipeline needs to score it
against an independent scan (villa [#192](https://github.com/ScrollPrize/villa/issues/192)): the
cell's position on the segment grid, the band centre and half-width in surface-volume layers,
and the scroll-space base point and surface normal from the segment's `x/y/z.tif` coordinate
maps.

```bash
python tools/export_depth_anchors.py data/ink-dataset/phercparis4/w00_20231016151002 \
    --out submission/depth_anchors
```

**Composition into 3D points is deliberately left to the consumer** —
`P(layer) = base + (layer − annotation_plane) · step · normal_hat` — because the normal's sign
and the layer step are conventions, and guessing them silently is how two pipelines agree on
numbers that mean different things. The sidecar states every assumption instead.

**The sign is still unverified (2026-10-18).** Negating the normal moves a typical w00 point by
about 5 voxels, but the distance-to-interface score on #192 comes out nearly the same either
way, so that score cannot decide it ([docs/12](../docs/12_depth_training.md), last update).
If you build on the anchors, run both signs.


---

MIT-licensed. Part of the [Vesuvius Challenge walkthrough](../docs/08_windows_reproduction.md).

---

## `score_label_free_threshold.py` — which threshold, without labels?

The [docs/27](../docs/27_label_free_threshold.md) run. Two passes, so the expensive one happens once:

```bash
# 1. read every saved leave-one-scroll-out prediction once into 256-bin histograms
uv run --project external/villa/ink-detection --no-sync python tools/score_label_free_threshold.py collect
# 2. apply the pre-registered rules to those histograms (no TIFF is opened)
python tools/score_label_free_threshold.py score
```

Per cell it keeps the annotated ink and non-ink populations inside the supervision mask (each
pixel once, and also the way `eval_validation.py` counts them, so the committed matrices can be
checked to reproduce) and the whole rendered sheet — the only thing a label-free rule may read.
The rules are a fixed 128, the other scrolls' F1-optimal threshold, Otsu on the sheet, and the
other scrolls' operating quantile; regret is F1 lost against the oracle threshold.

On the ink_9um leave-one-scroll-out models all 322 cells reproduce, the fixed 128 loses 0.06–0.14,
and borrowing the other scrolls' optimum (84–92) loses 0.007–0.016. The value does not carry to other
models: `run_open_label_replication.py` (same rules, released checkpoints, three scrolls they never saw)
finds optima of 98–141, where 87 loses 0.09–0.12 and borrowing within the same model still passes. The histograms are committed
(`runs/ink9um_scorecard/labelfree_hists.npz`, 1.1 MB), so step 2 runs without the predictions.
Paths to the predictions and labels are constants at the top of the file. No GPU.

## `fiber9_check.py` — does a 9 µm fiber map agree with a 2.4 µm one?

The [docs/28](../docs/28_fiber_9um_agreement.md) run. PHerc. 0139 segments carry a tifxyz mesh on the
native 9.362 µm scan and one on the 2.399 µm scan; native grid index (i, j) maps to the 2.399 µm grid by
the ratio of the grid shapes, so the same papyrus point is known in both scans.

```bash
PY=E:/envs/fiber9/Scripts/python.exe   # torch cu128 + nnunetv2 + pynrrd; villa main sparse checkout at D:/vw13
$PY tools/fiber9_check.py uv-check --out runs/fiber9/g1.json   # gate G1: image NCC at mapped vs shifted points
$PY tools/fiber9_check.py tiles                                # 20 non-overlapping 96x96 tiles per segment
$PY tools/fiber9_check.py run                                  # arms A/B at 9.362 um, reference R at 2.399 um (resumable)
$PY tools/fiber9_check.py score                                # gates G2/G3, H1-H3, bootstrap intervals
```

`uv-check` needs no fiber model and is the quickest way to see whether two meshes of one segment
share a parametrisation. `score` reads only the saved tiles and also writes `fiber9_maps.npz`
(1.3 MB, every 2-D map it scores), which is committed. GPU for `run` (about one minute per tile on an
RTX 5090; the 2.399 µm crops are read from the open-data bucket).

## `prepare_wide_volumes.py`, `prepare_wide_labels.py`, `run_widejitter.py` — 27-slice inputs for larger surface offsets

The [docs/31](../docs/31_wide_depth_jitter.md) run. The ink_9um recipe pools the central 84 planes of each
2.4 µm surface volume into 21 slices; `prepare_wide_volumes.py` pools the central 108 into 27 (slices 3–23
equal the old volume, checked per volume), and `prepare_wide_labels.py` copies the 21 label channels to
3–23 of a 27-channel array (read back and compared). With 27 slices the model's 17-slice window can move
±5 slices on real layers instead of ±2.

```bash
UVPY="uv run --project external/villa/ink-detection --no-sync python"
$UVPY tools/prepare_wide_volumes.py          # streams level 2 from the open-data bucket (~267 GB read, ~48 GB written)
$UVPY tools/prepare_wide_labels.py
python tools/run_widejitter.py configs      # control (jitter +-2) and jitter5 (+-5), seeds 42/43
python tools/run_widejitter.py train        # needs the feat/flat-depth-targets tree at D:/vw2/ink-detection
$UVPY tools/run_widejitter.py perturb        # 17 test renders per open-label segment (shifts to +-5, wander)
python tools/run_widejitter.py infer
$UVPY tools/run_widejitter.py score          # the pre-registered P1/P2 rules
```

## `segment_ink.py`, `check_segment_ink_alignment.py` — an ink model on one segment, shown in VC3D

Write-up with all checks and the Reader V3 comparison: [docs/32](../docs/32_segment_ink_vc3d.md).

**Update (2026-10-29):** VC3D built from villa main after #2358 (`e1aa625a6`) no longer reads
`ink-detections.json` from segment folders. Its Ink Detection panel lists only the images published with
a catalog surface, so the records below show in the 2026-09-19 build and the 2026-10-28 "VC3D Latest"
(villa `7154682e1`), not in later builds. The maps and the checks are unaffected; see
[docs/32](../docs/32_segment_ink_vc3d.md).

**v2 (2026-11-06): the map goes into VC3D's object store as a surface channel.** The store keeps an ink
map as a channel whose sides are whole multiples of the point grid (20 px per grid step here).
`--target store-folder` (now the default) writes `<work>/<segment>-store/`, an importable tifxyz folder
with the map as an `ink_<name>.tif` sidecar (VC3D: File → Object Store → Import from Folder, or
`vc_object_ingest --surface`); published meshes say `"uuid": "output_tifxyz"`, which the store refuses, so
the folder gets a UUID derived from the segment (the same on every run, old value kept as
`segment_ink_source_uuid`). `--target store --store objects.vcobj [--store-uuid UUID] --ingest-cmd ...`
adds the channel to a surface already in a store. `--prediction PRED.tif` skips rendering and inference.
**The old records below now need `--target legacy-json`.** Checked on PHerc0841 w00 (store tools from villa
main `baf5e605b`): all three maps come back from the store pixel-identical. VC3D's panel does not list
surface channels on villa main yet; that needs a VC3D change (see docs/32).

VC3D's Ink Detection panel lists, for each segment folder of the open project, the records in
`<segment>/ink-detections.json` and stretches each record's image over the segment's point grid.
`segment_ink.py` fills that file for a segment you choose: it renders the tifxyz mesh to a flat surface
volume (`vc_render_tifxyz`, 28 slices, `--flip-normals`, the orientation that reproduces the team's
published surface volumes), runs villa's unmodified `vesuvius.ink_detection.inference.infer` on it, and
adds a record. No VC3D change is needed. If you render yourself, keep `--flip-normals`: without it
`vc_render_tifxyz` writes the slices in the reverse order of the published volumes, and ink_9um then calls
the whole segment ink ([docs/25 §8.1](../docs/25_scouting_eligible_volumes.md): 99.7% of bytes agree only
after reversing z; best F1 falls to the trivial classifier's).

```bash
PY=external/villa/ink-detection/.venv/Scripts/python.exe   # villa's ink-detection environment
$PY tools/segment_ink.py SEGMENT_DIR --scroll PHerc0139 \
    --volume 20250728140407-9.362um-1.2m-113keV-masked.zarr \
    --checkpoint data/ink_9um/models/hybrid_3d2d-seed43/step-075000.pth --direction both
python tools/check_segment_ink_alignment.py WORK/<segment>_<name>.tif TEAM_MAP_ds8.jpg --out align.json
```

`SEGMENT_DIR` is a tifxyz folder (`meta.json`, `x/y/z.tif`) on the 9.362 µm scan, for example the
`mesh/<id>-on-<volume>-9.362um.tifxyz` folder of an open-data segment. `--direction both` also runs the
model with the layer order reversed and writes a second record, because which way the layers face is the
one thing that most often goes wrong on a new segment. The raw uint8 TIFFs and the render stay in
`<segment>/../_segment_ink`. On Windows the render runs through WSL (`render_wsl.sh`).

What goes into the segment folder, and why:
- `ink-detections/<name>.jpg` (and `<name>_reverse.jpg`). VC3D hides every non-JPEG record of a segment
  that also has a JPEG record, and catalog maps are JPEGs, so a TIFF would vanish on exactly the
  segments people compare against.
- `ink-detections.json`. Once this file exists VC3D reads it instead of `catalog-origin.json`, so when
  it is created the catalog's `ink_detections` records are copied in first. Existing records are kept.
  Ours carry the checkpoint, its sha256, the render, the layer direction and the raw TIFF's path.
  A record shows when its `segment_id` or `segment_long_id` equals VC3D's key for the segment: the
  folder name in builds since villa #2077 ("VC3D Latest", 2026-10-13 on), the `meta.json` uuid in
  older ones ("VC3D Stable"), so ours carry both.

Checked (2026-10-25): VC3D main `322cb0899`'s overlay controller, built with the CI image and run on these
folders, lists and loads our records on a plain segment, on the same segment keyed by its uuid as older builds
do, and next to a catalog record. On the 2026-09-19 release build the panel shows them on PHerc0139 w045
and lays them on the grid unflipped. The control,
a file holding only our record, hides the catalog map. Against the team's 2.4 µm catalog map, on two
segments (PHerc0814 20250925212701 is outside ink_9um's training set; PHerc0139 w045 is inside it, see below):

| segment | forward, as is | best flip | best shifted map | reversed layers |
|---|---|---|---|---|
| PHerc0814 20250925212701 | 0.220 | −0.02 | 0.042 | 0.035 (fails) |
| PHerc0139 w045 (20260126000000) | 0.389 | 0.078 | 0.081 | 0.017 (fails) |

The numbers are the correlation of the two maps, each blurred (σ 2) and reduced to the same size. The rule
was fixed before the runs: as-is is the best of the four flips, above 0.1, and above twice the best
shifted map. It checks that the map lands on the right pixels, not that it reads well: at 9 µm the
letters are much fainter than in the team's 2.4 µm map ([w045 side by side](../runs/segment_ink/pherc0139_w045_team_fwd_rev.png):
team, forward, reversed). Reports: [`runs/segment_ink/`](../runs/segment_ink).

Correction (2026-11-02): this paragraph first called both segments untrained. The ink_9um label set uses its
own PHerc0139 case numbers, and its case `pherc0139-w029` is the public w045, so w045 is a training segment
(jo-tud, [villa #2349](https://github.com/ScrollPrize/villa/pull/2349#issuecomment-6542288910)). The
placement check still passes; details in [docs/32](../docs/32_segment_ink_vc3d.md#check-2--the-map-lands-on-the-right-pixels).

Any checkpoint villa's `infer` loads works the same way (`--checkpoint`, `--name`, `--label`; reuse a render
with `--render-zarr`). Example (2026-10-26): KLAVIS's [Reader V3](https://github.com/DomRusso2/reader-v3) on
three PHerc0841 segments neither model was trained on (0814 and w045 above are in Reader V3's training set, so
they are not used here). Same render per segment, both directions; forward is the reading direction for both
models on all three:

| PHerc0841 segment | placement vs team map | letter-scale correlation | AUC vs human ink labels |
|---|---|---|---|
| w00 (20260220213127) | 0.355 → **0.666** | 0.022 → **0.101** | 0.772 → **0.916** |
| ag144 (20260220214732) | 0.352 → **0.678** | 0.026 → **0.121** | 0.681 → **0.834** |
| ag174 (20260221022814) | 0.376 → **0.627** | 0.031 → **0.115** | 0.756 → **0.853** |

Each cell is ink_9um seed43 step-075000 → Reader V3. Letter-scale correlation is the same comparison after
removing a ~48 µm blur from both maps (shifted maps ≤ 0.004); AUC is inside the open labels' supervision
mask (mean gain +0.131). The rules were fixed on w00 before inference and applied unchanged to ag144 and
ag174 afterwards. KLAVIS's own numbers for w00 are 0.881 (V3) and 0.722 (base), so the gap reproduces
through this render path, not just on his. Reader V3 also ran 3–6× faster here (384 px tiles: ~25 s per
direction against 75–160 s), and its w00 map has a staircase band along the left and bottom canvas edge.
[Side by side](../runs/segment_ink/pherc0841_w00_ink9um_vs_readerv3.png) (team map, ink_9um, Reader V3; zoom box
picked from the team map), numbers for [w00](../runs/segment_ink/pherc0841_w00_ink9um_vs_readerv3.json) and
[all three segments](../runs/segment_ink/pherc0841_ink9um_vs_readerv3_3seg.json).
Third-party checkpoints are re-saved without unpickling by [`convert_thirdparty_ckpts.py`](convert_thirdparty_ckpts.py).

Caveats: saving a segment over itself in VC3D currently deletes its subfolders (villa #2222, fix proposed
in #2223), and a catalog segment that VC3D re-downloads is replaced as a whole folder. In both cases,
run the tool again.
