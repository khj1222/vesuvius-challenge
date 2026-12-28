# Vesuvius Challenge — Progress Prizes

> An open challenge to read the carbonised Herculaneum papyrus scrolls from CT
> scans using ML and CV.
> **Our track is the Progress Prizes** — monthly, rolling, $500 to $20,000. Not
> a leaderboard: submissions are judged on how **useful, adopted and documented**
> the open-source contribution is.

This repository is one contributor's working record: a full local reproduction
of the official ink-detection pipeline, plus the tools, measurements and
upstream patches built on top of it. Everything here is MIT-licensed.

**A July 2026 Progress Prize was awarded to the held-out validation harness in
this repository.**
**A September 2026 Progress Prize was awarded to the ink-detection experiments here
(manual and pseudo labels, cross-scroll generalisation; docs/14–26).**

---

## 30-second orientation

- **Organiser**: Vesuvius Challenge, https://scrollprize.org
- **Entry task**: ink detection — an ink-labelled surface volume goes in, a
  segmentation model comes out, and the output is an ink probability map. The
  official framing is "one weekend from download to first prediction".
- **Prize tiers (monthly)**: $500 / $1,000 / $2,500 / $5,000 / $10,000 /
  $20,000, with "best submission of the month, $20,000" guaranteed every month
  and multiple submissions and awards permitted per month.
- **Submission**: one Google Form per round, linked from
  https://scrollprize.org/prizes. Note that **the form URL is specific to the
  round and the previous one closes**, so fetch it fresh each month.
- **Licence**: winning requires the method to be open-sourced permissively. This
  repository already is.

> This is **not a metric leaderboard**. The stated judging criteria are: released
> early, actually gets used, improves results on real data, fixes bugs in tools
> people rely on, reveals actionable information, and is well documented. See
> `docs/05_strategy.md`.

---

## Reproduction (2026-07-21)

The official `ScrollPrize/villa` ink-detection pipeline runs end to end on
native Windows with an RTX 5090 — download, training (20k iterations, ~1h31m),
inference. Greek capitals are legible in the first prediction.

| raw CT surface (input) | ink detection (output) |
| :--: | :--: |
| ![raw CT](docs/images/w00_surface.png) | ![overlay](docs/images/w00_overlay.png) |

Segment `w00_20231016151002` (PHercParis4). Every command, and the seven traps
that are not in the official tutorial:
**[docs/08_windows_reproduction.md](docs/08_windows_reproduction.md)**.

---

## What this repository adds

### 1. A held-out validation harness — [docs/09](docs/09_validation_harness.md)

Following the official tutorial trains with **zero validation data**: the
published segments carry no `_validation_mask`, so `val_every` iterates an empty
loop and the DRD and pseudo-F-measure metrics implemented in the repository
never run. Nobody could answer "did this change help?" with a number.

Four tools close that:
[`make_validation_mask.py`](tools/make_validation_mask.py) (deterministic
held-out splits taken by whole annotated region) ·
[`eval_validation.py`](tools/eval_validation.py) (threshold sweep, DRD/pFM, and
a per-region breakdown) · [`sweep_checkpoints.py`](tools/sweep_checkpoints.py)
(a curve over checkpoints) · [`run_cv_folds.py`](tools/run_cv_folds.py)
(unattended k-fold).

On our segment this took validation patches from **0 to 1,337**. Three-fold
cross-validation then established the two numbers everything else here is
measured against: **improvements below ~0.03 F1 are noise**, and **the last
checkpoint is not the best one** (two of three runs peak at 17k of 20k).

*This is the contribution that won the July 2026 Progress Prize, announced as
["an update to the ink tutorial that includes proper validation
data"](https://scrollprize.substack.com/p/335k-awarded-in-july).*

### 2. [`tools/ink_viz.py`](tools/ink_viz.py)

A prediction TIFF is 700 MB and looks black in a normal viewer. This turns one
into something legible: `stats` / `preview` / `surface` / `overlay` (ink drawn
over the raw CT). Usage in [tools/README.md](tools/README.md).

### 3. Where in z does the model find ink? — [docs/10](docs/10_depth_localization.md)

Ink annotation exists on **one slice of 65**, and depth is manufactured just
before training ([villa #192](https://github.com/ScrollPrize/villa/issues/192)).
So where does the evidence actually come from?
[`depth_profile.py`](tools/depth_profile.py) asks the model directly, by erasing
z bands (necessity) and by keeping only one (sufficiency);
[`depth_contrast.py`](tools/depth_contrast.py) asks the **raw CT with no model
involved**, measuring per-z ink-versus-background AUC — because asking only a
trained model is circular. The two independent measurements agree on
**z ~16-36 of 64**, and single-voxel intensity barely separates ink at all
(AUC <= 0.55).

### 4. Measured 3D ink labels — [docs/11](docs/11_measured_3d_labels.md)

The published annotation is **one slice at z=32**, and downstream it is
projected to a **fixed half-thickness of 1.0 voxel**.
[`make_3d_labels.py`](tools/make_3d_labels.py) replaces that constant with a
measurement: the centroid of each 64 px cell's occlusion profile, a median
filter over the cell grid, then interpolation to full resolution. The result is
`_inklabels3d.zarr` on the same grid and chunking as the label pyramid — 8
voxels thick, per-region centres from z 29.3 to 40.3. Per-pixel and argmax
estimators failed QC, and that record is in the document too.

### 5. Training on depth labels, and a three-arm comparison — [docs/12](docs/12_depth_training.md)

The 3D labels **could not be used**: the flat training loop folds z with
`amax(dim=2)` immediately before the loss, so a depth-resolved label and a plane
label are byte-identical as targets. That is part of why #192 sat open for 15
months. A `flat_depth_targets` gate computes the loss volume-to-volume, and a
`--z-window` inference flag reduces the prediction back to the usual 2D surface
map — so one harness measures every arm with the same ruler.
[`make_label_version.py`](tools/make_label_version.py) packages the three labels
as villa **label versions** (`_vN`): plane, constant band, measured band.

**Result (3 arms x 3 folds, 16 GPU hours).** Only the label differs; folds,
seed, config and schedule are identical.

| arm | band | 3-fold mean F1 | spread |
|---|---|---|---|
| v3 constant | 8 voxels, fixed | **0.8478** | 0.0076 |
| v2 plane | 1 voxel | 0.8441 | 0.0308 |
| v4 measured | 8 voxels, moving per pixel | **0.8098** | 0.0195 |

**The measured band comes last on all three folds** (-0.038 against the constant
band, above the 0.03 noise floor). But **v2 ~ v3**, so **thickness is not the
variable** — one voxel or eight scores the same, and the loss comes from moving
the band *per pixel*. The constant band reproduces the July 2D baseline
(0.8472), so depth-resolved targets are harmless in themselves. Circularity ran
in the measured band's favour — it was read out of a model trained on the
depthless annotation — and it still lost.

**So #192's premise is not supported on this segment.** The claim stops at "a
band built this way does not beat a fixed one", not "#192 is wrong".

A trap worth knowing: a depth-target model **must be reduced over the supervised
z column only**. Folding the whole volume with max drags in the unsupervised
range, where ink and background both saturate at 0.6-0.93, and the same
checkpoint collapses from **F1 0.80 to 0.53**. The symptom is a best threshold
pinned at 254.

| reduction | held-out pi (fold 1, step 17000) |
| :--: | :--: |
| whole z0-64 (the default) -> **F1 0.499** · z16-48 (`--z-window`) -> **F1 0.814** | ![z-window](docs/images/w00_z_window_before_after.png) |

**Two robustness checks** ([docs/12](docs/12_depth_training.md), final
sections): all six runs extended to 30k steps by full-state resume held the gap
at **0.036**, so the schedule was not cut short; and repeating the entire
pipeline on a second segment, `w02_20231031143852`, reproduced the 2D baseline
to within 0.001 (0.8235 against w00's 0.8232) while the gap **widened to +0.098
with a total ordering** — the best measured fold (0.7905) below the worst
constant fold (0.8133).

### 6. Scoring the released ink_9um models — [docs/14](docs/14_ink9um_scorecard.md)

The August 2026 `ink_9um` release ships checkpoints with **no performance
numbers on the model card**. Scoring all 14 of them on the three segments that
ship a validation mask gives an honest ceiling of **F1 0.74-0.77**, against
0.98+ on their own training pixels — a memorisation gap of 0.22 to 0.45. No step
is best everywhere, and two released seeds differ by 0.22 F1 at step 75k on the
same held-out region. (Not the first scoring of these checkpoints: KLAVIS posted
per-region scores for all 14 on 2026-08-18,
[ink9um-dense](https://github.com/DomRusso2/ink9um-dense); this page earlier said
otherwise.)

### 7. Cross-scroll generalisation, measured — [docs/15](docs/15_loso_cross_scroll.md)

Systematic numbers for open problem #7, scored against withheld annotation. The public recipe was
retrained three times, each with one scroll fully removed, and scored on that
scroll's entire annotation. Four parts:

- **Measurement** — the signal that survives a scroll boundary is **+0.06 to
  +0.17 F1 over the trivial "everything is ink" baseline**, across three
  scrolls. Honest-to-honest, that is a drop of 0.17 to 0.26 from a model's
  performance on its own scroll.
- **Nature** — it is **bias, not variance**: seeds differ by 0.01-0.03 where
  in-scroll seeds differ by 0.22, and ensembling two seeds recovers only
  +0.005 to +0.009.
- **Cost to repair** — **one annotated segment on the target scroll plus about 7
  GPU minutes** closes 82% of the gap (0.496 to 0.822 on seven segments the
  fine-tune never saw), saturating at 2,500 steps. **On a second scroll the same
  recipe closes 24%** ([docs/18](docs/18_uda_design.md)): the saturation point
  replicates, the magnitude does not.
- **A First Letters playbook**, with a measured expected value for each step.
- **The price of that repair** — rebuilding the fine-tune on nested subsets of one
  segment's annotation: **half the annotation keeps 89% of the benefit for 0.033
  F1**, a fifth keeps 71%, an eighth 56%. So "annotate one segment" now carries a
  number, and the number says annotate half of one. ⚠️ That 71% has since been
  **corrected by a pre-registered follow-up** ([docs/20](docs/20_annotation_targeting.md)):
  it is a property of *that subset*, not of that budget — another subset at a
  slightly smaller budget keeps **82.9%**.

Two appendices record hypotheses put to the test rather than defended. One is ours,
**rejected** by a **pre-registered** follow-up arm: the aligned representation's
advantage is not domain match but representation quality, and the retraction was
posted upstream. The other is a reviewer's explanation of *why* — checked by reading
the published pyramids, which turn out to be mean-built and to leave z alone, so one
aligned voxel averages **64 acquired voxels** where a native one is a single
acquisition.

### 8. Running the render path on an unseen scroll — [docs/16](docs/16_first_letters_render.md)

The full path from an S3 mesh to a prediction on PHerc1447, with every stage
timed. **It works, and it reads nothing**, exactly as docs/15 predicted. The
negative result matters because it shows the playbook's scouting step does not
achieve its purpose: the prediction cannot say where to annotate, so
unsupervised domain adaptation has to come first.

### 9. Auditing the corpus's own held-out masks — [docs/17](docs/17_holdout_audit.md)

Three of ink_9um's 29 segments ship a validation mask, and every honest number
on this corpus rests on them. All three are **cut through annotated regions**
rather than taken whole; on `pherc0139-w016` no leak-free held-out subset exists
at all, because 99.1% of its held-out pixels sit within two training patches and
the remainder contains no ink.

Whether that adjacency pays needed no new training — the released checkpoints
trained on those segments and our leave-one-scroll-out arms never saw them, so
scoring both over the same distance strata separates leakage from difficulty.
The control is nearly flat while the trained model gains **+0.14 and +0.07 F1
more** on the held-out pixels nearest its training pixels.
[`audit_holdout_masks.py`](tools/audit_holdout_masks.py) does this for any
segment.

### 10. Can a model adapt to a scroll nobody has labelled? — [docs/18](docs/18_uda_design.md)

docs/16 ends at a wall: direct transfer reads nothing, and the prediction cannot
say where to annotate, so unsupervised adaptation has to come first. This is that
question, run as three arms whose **design, prediction and decision rule were each
committed publicly before the run**.

| arm | predicted | measured | verdict |
|---|---|---|---|
| **A** spectrum matching | 0–20% of the gap | +0.005 F1, median 9.1% | no effect |
| **B** entropy minimisation (TENT) | 10–40% | **−0.041 F1**, 0 of 14 cells, AUC 0.66 → 0.48 | **harms**; prediction refuted |
| **C** pseudo-label self-training | −10% to +15% | **+0.030 F1**, 14 of 14 cells, **+9.5%** | improves, at the noise floor |
| **D** the same, transductive | +5% to +30% | **+0.046 F1**, 14 of 14 cells, **+14.3%** | improves, past the floor |

**All four rows are Paris4.** Replicated on 1667 (2026-08-31, 90 more cells), arm C
stays inside the noise floor at every step and **arm D is negative at every step** —
so the label-free result does not cross between scrolls, and neither does the size
of what an annotation buys.

Two things are worth taking away from it. **Arm B's own objective is
anti-correlated with quality** — the entropy it minimises falls monotonically the
whole way down while AUC falls to below chance, so no label-free early stop built
on that objective could have caught it; the only correct choice was not to start.
And **arms C and D price the annotation**: with the base checkpoint, the recipe
and the step count held fixed, a human annotation on one segment buys +0.320 F1 on
seven segments, while the model's own confident predictions buy +0.030 on a
different segment and +0.046 on the sheets it is about to read. **The annotation
is worth about seven times the best label-free method** — and that label-free 14%
is what you can have on a scroll nobody has annotated yet.

One of the four predictions was wrong, in the direction not considered. That is
what committing them in advance was for.

### 11. Does it matter *where* you annotate? — [docs/20](docs/20_annotation_targeting.md)

The label-efficiency curve says how much annotation is worth. This asks which part,
holding the budget at a fifth of one segment and changing only which regions are
annotated — four subsets picked by rules fixed before the runs.

It matters, and the rule I expected to win lost. The four arms span **0.0373 F1**,
above the noise floor, with the **ordering identical in both seeds** and one subset
best on **all seven** scored segments; ranking candidate regions by the model's own
disagreement picked the *worst* of them, so uncertainty sampling is reported as
failed. What replaces it is a correction to our own published number: at that budget
the achievable range is at least **70.8% to 82.9%** of the benefit, and the curve in
section 7 sits at the bottom of it.

### 12. Four attempts on the aligned-over-native gap — [docs/21](docs/21_snr_augmentation.md)–[23](docs/23_blur_exposure.md)

The same sheet scores **0.053 F1** better rendered aligned than native, and the
mechanism is measured. So: can a model be trained not to care?

| | intervention | outcome |
|---|---|---|
| [docs/18](docs/18_uda_design.md) arm A | filter the native input to match aligned spectra | ran; +0.005 F1, no effect |
| [docs/21](docs/21_snr_augmentation.md) | train with noise calibrated to the difference | **stopped by its own calibration**: native is *smoother*, not noisier — 24 of 24 cells |
| [docs/22](docs/22_blur_augmentation.md) | train with blur calibrated to the difference | **stopped**: the calibrated sigma 0.78 is already inside the recipe's 0.5–3.0 |
| [docs/23](docs/23_blur_exposure.md) | apply that blur to 50% of patches instead of 2.7% | ran; **−0.012 F1**, seeds disagreeing in sign, no effect |

Two ran and returned nothing; two were stopped before they consumed GPU time, by
calibrations their own pre-registrations had specified in advance. The advantage the
aligned rendering gives you cannot be recovered by anything here that does not use
labels — which is what turns "render aligned" from a preference into an instruction.

### 13. Which threshold, on a scroll nobody has labelled? — [docs/27](docs/27_label_free_threshold.md)

Every honest F1 above picks its threshold with labels. On a new scroll there are none,
and the usual fallback is 0.5 (128 of 255). Four rules, fixed and committed before any
was scored, rescored on the 322 saved leave-one-scroll-out cells:

| rule (steps 10k/20k) | Paris4 | 1667 | 0139 |
|---|---|---|---|
| fixed 128 | −0.113 | −0.056 | −0.145 |
| **other scrolls' optimum (84–92)** | **−0.014** | **−0.007** | **−0.016** |
| Otsu on the sheet | −0.050 | −0.022 | −0.055 |
| other scrolls' operating quantile | −0.025 | −0.002 | −0.020 |

(F1 lost against the oracle threshold; the noise floor is 0.03; leave-one-scroll-out
models.) I predicted no rule would pass everywhere; two did.

**Then a pre-registered replication overturned the number.** On three scrolls the released
checkpoints never saw (PHerc0841, 0009B, 0500P2, labels newly published in the open data),
the released models want **98–141**: the 87 recommended above loses **0.09–0.12** on every
scroll, while 128 is within the noise floor. Borrowing the optimum from other scrolls scored
*with the same model* passes again (0.003–0.009). So the method transfers, the number does
not: find your model's own optimum on scrolls you can score, and do not carry a threshold from
one model to another. [`score_label_free_threshold.py`](tools/score_label_free_threshold.py),
[`run_open_label_replication.py`](tools/run_open_label_replication.py). To use the method on your
own model: [`borrow_threshold.py`](tools/borrow_threshold.py) (`calibrate` on labelled segments,
`apply` to the unlabelled scroll; on the replication's data it reproduces every cell's optimum and
each scroll's borrowed threshold and losses, for all 14 checkpoints).

**A third test narrowed it** ([docs/29](docs/29_threshold_other_recipes.md), pre-registered): on public
checkpoints trained with dense pseudo-labels (KLAVIS `ink9um-dense`, Nieuwlaar `dense-native`), the
same scrolls, borrowing the value failed on PHerc0500P2 (0.062 lost; its optimum sits ~25 grey levels
below the other two), and so did 128. Borrowing the *quantile* held on all three (0.003–0.010), as it has in
every test so far. Three of my four predictions failed. `calibrate`'s own check shows the 0.06 loss, so
a user sees which case they are in; `apply --rule quantile` is the safer default for an unfamiliar model.

### 14. How much of a 2.4 µm fiber reading survives at 9 µm? — [docs/28](docs/28_fiber_9um_agreement.md)

PHerc. 0139 has segment meshes on both its 9.362 µm and its 2.399 µm scan, on one UV grid, so the
same papyrus can be read at both resolutions without a registration step. Image correlation at the
mapped points is 0.60–0.84 against ≤ 0.16 one vertex off. Pre-registered before any model ran; 100
tiles on five segments, on a scroll none of the models trained on; a 2.399 µm fiber model
(`fiber_ink_4class_selfdistill`) as the reference:

| 9.362 µm model | F1 vs the 2.4 µm reading | no-correspondence null |
|---|---|---|
| `fiber_hz_vt` (7.91 µm hand traces) | 0.691 | 0.453 |
| `afv_fiber_9um` (its 9 µm fine-tune) | 0.685 | 0.439 |

Some fiber information survives at 9 µm. The loss is mostly recall: the 9 µm models mark 30% of the
surface as fiber against 42%, and four fifths of what they mark sits next to reference fiber. The
fine-tune and its parent are indistinguishable here (−0.005 [−0.021, +0.009]); I predicted it would
lead by 0.03. This is agreement with a model-made reference, not accuracy, and a presence map cannot
test whether touching fibers stay separate. [`fiber9_check.py`](tools/fiber9_check.py).

### 15. Does an ink reader need training against a surface that is off? — [docs/30](docs/30_surface_offset_robust_ink.md)

A traced surface that sits a little off the sheet feeds the ink model the wrong depths. Pre-registered:
the released `ink_9um` checkpoints fine-tuned 10,000 steps with and without an in-patch depth wander
(a smooth, spatially varying shift of up to 2 slices inside each training patch), two seeds, scored on
the five open-label segments of three scrolls none of them trained on, under clean, shifted and
wandering renders.

**It did not help.** On wandering renders the wander arm scored 0.005–0.006 F1 *below* the control
(the rule needed +0.015), with no clean-render cost. The reason is in the controls: every model,
released or fine-tuned, loses only 0.009–0.019 F1 to a 2-slice wander, because the recipe already
jitters the whole depth window by ±2 slices. What remains is one-sided (a 1–2 slice shift one way costs
about 0.02) and offsets larger than the 21-slice renders can hold, which this study could not test
(section 16 does).
Checked: the augmentation ran on 40 of 40 sampled training patches and 0 of 40 in the control; clean
scores reproduce docs/27 to 5e-7. [`run_segrobust.py`](tools/run_segrobust.py).

### 16. And larger offsets? — [docs/31](docs/31_wide_depth_jitter.md)

The published 2.4 µm surface volumes hold more depth than the recipe uses: pooling all of it gives 27
slices instead of 21, room to move the model's 17-slice window ±5 slices (≈ ±48 µm) on real data
([`prepare_wide_volumes.py`](tools/prepare_wide_volumes.py),
[`prepare_wide_labels.py`](tools/prepare_wide_labels.py)). Pre-registered: the same fine-tune with the
recipe's whole-window jitter widened from ±2 to ±5 slices, two seeds, the same five held-out segments,
17 renders each (shifts up to ±5 slices, smooth wander up to 5).

**It did not help either:** +0.001 and +0.007 F1 on 3–5 slice offsets (the rule needed +0.015), with no
cost on clean renders. **The measurement worth keeping:** the released reader loses **0.14–0.17 F1 when
the surface is 5 slices off one way and 0.03–0.04 the other way**, and already 0.06–0.08 at 3 slices.
Training on those offsets does not buy it back, and why the loss is one-sided is still open (a post-hoc
depth profile did not explain it per scroll). Checked: clean scores equal docs/30's exactly.
[`run_widejitter.py`](tools/run_widejitter.py).

### 17. Any ink checkpoint on a segment, opened in VC3D — [docs/32](docs/32_segment_ink_vc3d.md)

VC3D's Ink Detection panel shows the maps the catalog ships; nothing in VC3D runs an ink model on a
segment. [`segment_ink.py`](tools/segment_ink.py) does it in one command: render the tifxyz mesh with
VC3D's `vc_render_tifxyz`, run villa's unmodified `infer` with any checkpoint it loads, and write a JPEG
plus an `ink-detections.json` record next to the catalog's, in both layer directions. No VC3D change.
VC3D's own overlay code reads the records (8 of 8 test cases, and by eye in the release build), and
[`check_segment_ink_alignment.py`](tools/check_segment_ink_alignment.py) confirms against the team's map
that they land on the right pixels (two scrolls, flips and shifted maps as controls). *Update
2026-10-29:* VC3D built from villa main after #2358 shows only catalog-published ink images, so these
records show in builds up to the 2026-10-28 "VC3D Latest", not later ones ([docs/32](docs/32_segment_ink_vc3d.md)).
For later builds the map goes into VC3D's object store instead: see section 18 and [docs/37](docs/37_ink_maps_as_vc3d_channels.md).

**Swapping the checkpoint:** KLAVIS's Reader V3 through the same path, on three PHerc0841 segments
neither model trained on, raises AUC against the open human labels from 0.68–0.77 (ink_9um) to
**0.83–0.92**, places better against the team's map (0.35–0.38 → 0.63–0.68), and runs 3–6× faster. This
reproduces KLAVIS's published gap through a different render path; it is not a new claim about the
model. Reversing the layers costs either model most of its AUC, which is why the tool writes both.

### 18. Ink maps on VC3D surfaces after the object-store move — [docs/37](docs/37_ink_maps_as_vc3d_channels.md)

Since villa #2358, VC3D keeps segments in an object store and its Ink Detection panel lists only the ink
images the catalog publishes, so a map you made yourself had no supported way onto a surface. The store
already has a place for one: a *surface channel*, an image at a whole multiple of the point grid.
[`segment_ink.py`](tools/segment_ink.py) v2 writes its map there as an `ink_<name>` channel (an importable
tifxyz folder, or into an existing store). [`ink_sdk_channel.py`](tools/ink_sdk_channel.py) does the same
for [ink-sdk](https://github.com/LimeGS/ink-sdk) runs, one model or a whole battery: it recomputes the
renderer's auto-crop offset, undoes ink-sdk's transposes, flips, pooling and ROI, and refuses what it
cannot place exactly. Checked on PHerc0841: synthetic runs are placed back with 0 px different, a real
ink-sdk run agrees with segment_ink's map at correlation 0.99994, and every set of channels comes back
from the store with identical pixels.

The last step, the panel listing those channels, is a three-file VC3D change (+147/−18) on our fork,
[`khj1222/villa` `feat/vc3d-ink-surface-channel`](https://github.com/khj1222/villa/tree/feat/vc3d-ink-surface-channel),
not in villa: we asked the VC3D maintainers before opening a pull request and had no answer. VC3D's own
`test_ink_detection_overlay`, with two channel cases added, passes 9 of 9 in villa's CI image. Checked by
hand on the first version of the change: built with it, the panel lists and draws both maps on the w00
surface; built from main, it offers nothing.

### 19. Which depth direction shows the ink? — [docs/38](docs/38_ink_side_per_input.md)

![Studio on three scrolls: the default map against the ink side](runs/ink_side/team_volumes_before_after.jpg)

An ink model sees letters in one depth order of the stack and is nearly blind in the other.
[ink-sdk](https://github.com/LimeGS/ink-sdk) saves both maps but presents one as the result, fixed per model.
On our runs the right one depends on how the segment was rendered instead, and is the same for all five public
9 µm models we ran. On open-data surface volumes Studio's default map scores AUC 0.49–0.65 and its other map
0.87–0.96. On ink-sdk's own renders of the same five segments (three scrolls) it is the four other readers whose
default is blind: 0.50–0.64 against 0.81–0.95. Settle the side once per input and use it for every model. Label-free
rules for the side can fail: keeping the map that spreads or separates more (PHerc1447 w058), and the outer-to-inner
rule from the mesh's shape (PHerc0500P2 s1).

---

## Upstream contributions to ScrollPrize/villa

- **[PR #1249](https://github.com/ScrollPrize/villa/pull/1249)** — community
  projects listing. **Merged 2026-07-31**, putting the harness on
  scrollprize.org's community tools list.
- **[PR #1234](https://github.com/ScrollPrize/villa/pull/1234)** — make
  `create_label_zarrs` stream striped TIFFs. The existing code builds the whole
  pyramid in memory and dies allocating 25 GiB (only tiled TIFFs streamed).
  Found while building masks for the harness; verified byte-identical to the
  tiled path across six levels and on a real 32249x51380 image. **Merged
  2026-08-14** (review round: derive the 2D pyramid in memory, 114.5s -> 66.5s).
- **[PR #1535](https://github.com/ScrollPrize/villa/pull/1535)** —
  `flat_depth_targets`, opening up label-depth experiments that the flat loop
  otherwise makes impossible, plus `--z-window` at inference. **Closed
  2026-09-03 without review**, automatically: this repository closes a pull
  request after 14 days without activity. (Its predecessor
  [#1434](https://github.com/ScrollPrize/villa/pull/1434) was closed on
  2026-08-18 asking for `CONTRIBUTING.md` compliance and for the never-measured
  `mean` reduction to be dropped; both were addressed.)
- **[PR #1608](https://github.com/ScrollPrize/villa/pull/1608)** —
  `make_holdout_config.py` expands the label contract into experiment configs,
  adds `--exclude-scroll` / `--exclude-segment`, and renormalises batch quotas
  over surviving scrolls. Another contributor reviewed the quota logic and found
  a crash, since fixed. **Automatically closed on 2026-09-19 for inactivity;
  not merged.** The placeholder-only dataset layout described in the original
  writeup applied to `merge-ink-pipelines`, not to `main`.

Three fixes for friction met while running the September study were first opened
2026-08-31 against `merge-ink-pipelines`. After the pipeline moved on `main`, the
old PRs were closed and current-main replacements were opened on 2026-09-04:

- **[PR #1661](https://github.com/ScrollPrize/villa/pull/1661)** — the patch
  cache keys on paths, so regenerating a mask in place leaves training on
  supervision that no longer exists: 1,266 patches found before and after a mask
  was halved under it, against 1,162 in a fresh directory. Fingerprints the
  label assets by name and size, which costs 8 ms per 6,429-file array and keeps
  the warm path at 0.03 s. **Closed and replaced by current-main
  [#1701](https://github.com/ScrollPrize/villa/pull/1701), merged 2026-09-21** (after a
  review asking for file modification times in the fingerprint, which was added).
- **[PR #1662](https://github.com/ScrollPrize/villa/pull/1662)** — `infer`
  crashes on native Windows because `torch.compile` returns lazily and Triton
  has no Windows build, so `TritonMissing` is raised at the first forward, past
  the `except` meant to catch it. Falls back at the first forward instead.
  **Closed and replaced by current-main
  [#1703](https://github.com/ScrollPrize/villa/pull/1703), merged 2026-09-28** (after a
  review found a recompile on a later, differently sized batch; every compiled call is
  now guarded).
- **[PR #1663](https://github.com/ScrollPrize/villa/pull/1663)** —
  `prepare_9um_isotropic_input` dies on the final directory rename when anything
  holds a handle (`WinError 5`), discarding a completed conversion. Retries, and
  if it still cannot publish, says so and keeps the staged output. **Closed and
  replaced by current-main
  [#1705](https://github.com/ScrollPrize/villa/pull/1705)**, unreviewed; the repository's
  28-day limit closes it on 2026-10-03.
- **[PR #1471](https://github.com/ScrollPrize/villa/pull/1471)** — not ours. Its
  author asked for this repository's striped masks to be run against their
  branch; that check found the outputs identical to the in-memory path across 42
  variants and 9.7 billion voxels, and found one crash the branch introduces —
  a strip of exactly one row — with a fix verified against the parent tree.
  The author incorporated and credited that fix, and the PR **merged to `main`
  on 2026-09-10**. Its final source-chunk-major rewrite passed upstream CI but
  was not re-tested by this project; the 42/42 result belongs to the earlier
  revision actually tested here.
- **[PR #1796](https://github.com/ScrollPrize/villa/pull/1796)** (`main`, **merged 2026-10-08**) —
  Copy-model TTA flips and rotates the input volume but left the two direction-prior
  vectors' components alone, so each variant saw a prior pointing the wrong way.
  Transports the components; a model returning its own priors now gets them back
  (mirror TTA max error 6.08 before, 3.6e-7 after; `runs/tta_main/tta_console.txt`).
  Real-data effect on six manually labelled Paris 4 cubes is mixed and is not claimed
  as a gain. Evidence: `runs/tta_main/`.
- **[PR #1803](https://github.com/ScrollPrize/villa/pull/1803)** (closed 2026-09-25: the
  same pass-through merged first in another contributor's #1886) —
  `render_ink.py` could not pass `--scale-segmentation` to the renderer, so a mesh in
  a coarser frame rendered an all-black strip and exited 0 (villa #1660). Adds the
  opt-in flag, default 1.0, no auto-detection. Evidence: `runs/render_scale_main/`.
- **Six Hugging Face PRs** on `scrollprize/PHerc.1667-iteration-{0..5}` — the model
  cards describe the input convention three different ways and all three saturate the
  model (villa #1659, found by jonmarrs); the transform the paper names computes
  `clip(x, 0, 200) / 255`. Card and docstring only, weights untouched. Evidence:
  `runs/hf1667_input_example/`.
- **[Issue #1231](https://github.com/ScrollPrize/villa/issues/1231)** — asking
  whether the missing `_validation_mask` on published segments is intended.
  Triaged and assigned; no reply yet.
- **[Issue #192](https://github.com/ScrollPrize/villa/issues/192)** — the
  three-arm result reported on the original issue.
  [`export_depth_anchors.py`](tools/export_depth_anchors.py) exported the
  measured band as scroll-coordinate anchors (7,005 cells with normals, with the
  unverified assumptions spelled out in a sidecar), and a third party scored
  them against an independent 1.129 um scan: the band's centre sits a median 2.0
  voxels from the independently observed surface. That shows the band is near an
  interface, not that its per-cell movement follows one: a later port of the
  recipe to an IR-labelled fragment found the movement tracks the surface no
  better than a constant band
  ([correction in docs/12](docs/12_depth_training.md#independent-check-is-the-band-where-it-says-it-is)).
- **[Issue #1611](https://github.com/ScrollPrize/villa/issues/1611)** — the
  renderer waits forever when remote streaming stalls, with a workaround and the
  evidence that it finishes the job. Retested on 2026-08-31 against the current
  release build, where the stall did not reproduce in three runs against four of
  four on the build originally reported, so we recommended closing our own issue
  — while noting the unbounded waits are still in the source.

---

## Quick start

```
1. Follow docs/08_windows_reproduction.md (a self-contained walkthrough).
   In short: clone villa -> uv sync (cu128) -> hf buckets sync (~86 GB)
             -> train (20k) -> infer (--no-compile) -> visualise with tools/ink_viz.py
2. Add your own layer on top, then submit (docs/03_submission.md).
```

> The old `src/` tree (InkUNet, `inklabels.png`, numbered TIFFs) targets the
> **dead 2023 Kaggle format**. The current pipeline is zarr plus villa
> `koine_machines`, as in the walkthrough above; `src/` is kept for reference
> only.

## Repository layout

```
vesuvius-challenge/
├── README.md            <- this file
├── CLAUDE.md            <- session bootstrap (state, conventions, next actions)
├── requirements.txt     <- system Python 3.10 + cu128
├── docs/                <- 01-07 orientation · 08 reproduction · 09 validation harness
│                           10 depth localisation · 11 3D labels · 12 depth training
│                           13 September scouting · 14 ink_9um scorecard
│                           15 cross-scroll LOSO · 16 First Letters render
│                           17 held-out mask audit · 18 adaptation ladder
│                           20 annotation targeting · 21-23 the aligned-gap attempts
│                           24 pseudo-label validation · 25 scouting
│                           26-27, 29 thresholds · 28 9 µm fibres · 30-31 depth offsets
│                           32, 37 ink maps in VC3D · 33-36 November measurements
│                           38 which depth direction shows the ink
│   └── images/          <- before/after figures
├── configs/             <- training configs where validation actually runs
├── tools/               <- ink_viz, the validation harness, depth measurement,
│                           3D labels, anchor export, held-out audit, label budgets
├── src/                 <- dead 2023 Kaggle-format scaffold (reference only)
└── submission/          <- submission packages and upstream drafts
```

> Training and inference themselves run in `external/villa` (gitignored, the
> official pipeline). Data, checkpoints and TIFFs are not committed.

## Status

- [x] Orientation docs (verified against scrollprize.org, 2026-07-19)
- [x] **Pipeline reproduced end to end** (2026-07-21) — Greek legible in the first prediction
- [x] **Held-out validation harness** (2026-07-25) — validation patches 0 -> 1,337
- [x] **July round submitted** (2026-07-26) -> **Progress Prize, $1,000**
- [x] **#192 3D-label experiment** (2026-08-09) — 3 arms x 3 folds, a negative result
- [x] **Robustness** (2026-08-15/16) — 30k extension holds the gap; `w02` replicates it wider
- [x] **Two upstream PRs merged** — #1249 (2026-07-31), #1234 (2026-08-14)
- [x] **An invited external review reached `main`** — third-party #1471 incorporated
      this project's one-row-strip fix and 55-variant verification, then merged 2026-09-10
- [x] **September track measured** (2026-08-22/26) — ink_9um scorecard, three LOSO arms,
      fine-tune cost curve, the render path on an unseen scroll
- [x] **August round submitted** (2026-08-29)
- [x] **September track measured** (2026-08-29/30) — held-out mask audit
      ([docs/17](docs/17_holdout_audit.md)), the label-efficiency curve, and the
      pre-registered adaptation ladder ([docs/18](docs/18_uda_design.md))
- [x] **Annotation targeting** (2026-08-31) — where you annotate moves F1 by 0.037 and
      corrects our own label-efficiency number ([docs/20](docs/20_annotation_targeting.md))
- [x] **The aligned-over-native gap closed as a research target** (2026-09-01) — four
      pre-registered attempts, two stopped by their own calibrations
      ([docs/21](docs/21_snr_augmentation.md)–[23](docs/23_blur_exposure.md))
- [x] **Eligible-volume scouting** (2026-09-19) — 43 public surfaces in three
      scrolls, neither orientation producing a candidate under the control-calibrated
      gate; 20 eligible volumes without public meshes untested
      ([docs/25](docs/25_scouting_eligible_volumes.md)).
- [x] **Fixed-threshold fine-tuning** (2026-09-20) — Paris4 0.485→0.790 and 1667
      0.531→0.629 with a separately calibrated, frozen threshold
      ([docs/26](docs/26_fixed_threshold_finetuning.md)).
- [x] **September round submitted** (2026-09-20) —
      [form answers as submitted](submission/2026-09_form_answers.md).
- [x] **Two more upstream PRs merged** — #1701 (2026-09-21), #1703 (2026-09-28).
- [x] **Label-free threshold selection** (2026-10-02) — pre-registered twice. Borrowing a
      model's own optimum from other scorable scrolls stays within the noise floor on six
      scrolls; the specific value (84–92) held for leave-one-scroll-out models and failed for
      the released ones (which want 98–141) ([docs/27](docs/27_label_free_threshold.md)).
- [x] **9 µm fiber agreement** (2026-10-04) — pre-registered. On PHerc. 0139, 9.362 µm fiber
      maps agree with a 2.399 µm reading of the same surface at F1 0.69 (null 0.45); the 9 µm
      fine-tune does not move it ([docs/28](docs/28_fiber_9um_agreement.md)).
- [x] **Copy TTA direction priors merged** — #1796 (2026-10-08).
- [x] **Threshold tool offered upstream** — villa #2012 (opened 2026-10-09, closed unmerged 2026-10-21:
      the maintainers advise against binarizing ink predictions).
- [x] **Threshold rules on dense-label checkpoints** (2026-10-09) — pre-registered; borrowing the value
      fails on one of three scrolls, borrowing the quantile holds
      ([docs/29](docs/29_threshold_other_recipes.md)).
- [x] **Depth-wander training for surface offsets** (2026-10-11) — pre-registered; no gain within
      ±2 slices, where the released recipe is already tolerant ([docs/30](docs/30_surface_offset_robust_ink.md)).
- [x] **Wider jitter for 3–5 slice offsets** (2026-10-13) — pre-registered; no gain. The released reader
      loses 0.14–0.17 F1 at 5 slices one way, 0.03–0.04 the other ([docs/31](docs/31_wide_depth_jitter.md)).
- [x] **Any ink checkpoint on a segment, in VC3D's Ink Detection panel** (2026-10-25/28) — `segment_ink`;
      read by VC3D's own overlay code, placement checked on two scrolls; Reader V3 through it beats
      ink_9um on three held-out PHerc0841 segments, AUC +0.131 ([docs/32](docs/32_segment_ink_vc3d.md)).
- [x] **The 7–8 px offset in 2.4→9 µm transferred labels** (2026-10-29) — pre-registered. The offset is
      present on public data (6 of 7 segments). Models trained on such labels show no shift this instrument
      can resolve, and shifting their maps back costs 0.004–0.009 AUC, so stage 2 was not run
      ([docs/33](docs/33_label_offset_9um.md)).
- [x] **The Paris 4 3D ink model on held-out scrolls** (2026-10-30) — pre-registered; partial transfer
      (AUC 0.64–0.86, positive control 0.91), below ink_9um on 3 of 4 segments
      ([docs/34](docs/34_paris4_3d_ink_cross_scroll.md)).
- [x] **That 3D model fine-tuned at 9.6 µm** (2026-10-30) — pre-registered; invalid under its own rule
      (validation AUC 0.57/0.60 < 0.75), and below ink_9um on all four held-out segments
      ([docs/35](docs/35_paris4_3d_ink_9um_finetune.md)).
- [x] **villa main's default augmentation vs the released recipe's** (2026-10-31) — pre-registered, then
      withdrawn before any run: the released recipe's `default` preset already builds main's graph
      ([docs/36](docs/36_main_default_augmentation.md)).
- [x] **Ink maps on VC3D surfaces after the object-store move** (2026-11-14/17) — segment_ink v2 and
      ink-sdk runs written as `ink_*` surface channels, placement checked to 0 px; the panel change that
      lists them is on our fork, not in villa ([docs/37](docs/37_ink_maps_as_vc3d_channels.md)).
- [x] **The ink side depends on the input, not on the model** (2026-12-26) — five public 9 µm models on five
      labelled segments, as surface volumes and as mesh renders; ink-sdk's per-model default is the blind map
      for one model family on either kind of input ([docs/38](docs/38_ink_side_per_input.md)).
