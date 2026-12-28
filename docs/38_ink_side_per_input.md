# 38 — Pick the ink side per input, not per model: five public 9 µm readers, before and after

**Status: measurement on public data, 2026-12-15 and 2026-12-26.** The model table was made first, for another question,
and the direction problem was noticed in it, so the surface-volume result and the first mesh render (PHerc0841 w00) are
not pre-registered. For the four other mesh renders the prediction and the decision rule were written down before
rendering ([`PREDICTION_mesh_renders.md`](../runs/ink_side/PREDICTION_mesh_renders.md), not posted in advance): it held
for two segments and was **wrong for one**. Code: [`tools/ink_side_check.py`](../tools/ink_side_check.py). Evidence:
[`runs/ink_side/`](../runs/ink_side).

## In short

An ink model reads a rendered stack in one of two depth orders. In one it sees the letters, in the other it is
nearly blind. [ink-sdk](https://github.com/LimeGS/ink-sdk), a tool that runs many public ink models, computes
both maps and presents one of them as the result (`primary`, `preview.tif`). Which one is fixed **per model**: `forward`
for the 9 µm readers, and `reverse` for Studio, whose recipe stacks the planes of a `vc_render_tifxyz` render deepest
first.

On our runs the correct one depends on **the input**, and is the same for every model. The same five labelled segments
(three scrolls), given to the same five models in two ways:

| input | side that shows ink | Reader V3, Argus V3, Rectina m4, Reader V4: default `forward` | Studio: default `reverse` |
|---|---|---|---|
| surface volume from the open-data bucket (2.2–2.4 µm, pooled to about 9 µm) | `forward`, 25 of 25 runs | right | **wrong**: AUC 0.49–0.65, other map 0.87–0.96 |
| ink-sdk's own render of the catalog mesh, no umbilicus | `reverse`, 25 of 25 runs | **wrong**: AUC 0.50–0.64, other map 0.81–0.95 | right |

So on either kind of input, one family's default map is the blind one. If you only open the default map, a
readable segment looks empty.

The reason is one flag. ink-sdk, without an umbilicus, renders a mesh without `--flip-normals`, and the planes come out in
the opposite order to the bucket's volumes. We checked that by matching layers, without labels: against the team's own
9 µm volumes for PHerc0009B and PHerc0500P2, and against our `--flip-normals` renders for PHerc0841. The order is opposite on all
five, and render and reference sit on each other at zero pixels of offset
([`mesh_placement.json`](../runs/ink_side/mesh_placement.json) has the four new ones; the labels are a separate matter, see Limits).

![Studio on three scrolls: default map against the ink side](../runs/ink_side/team_volumes_before_after.jpg)

*Open-data surface volumes of three scrolls. The "before" and "after" maps come from the same run and the same
weights; only the map you open differs. Each window is the 1000 × 1000 px window with the most labelled ink (a rule,
not a pick by eye). All maps are drawn on the same 0–1 scale. The AUCs are for the whole segment, not the window.
Studio was trained on this PHerc0009B segment and on PHerc0841, so its "after" maps are not held-out results: compare its
two sides, not Studio with Reader V3.*

![Reader V3 on mesh renders of three scrolls: default map against the ink side](../runs/ink_side/mesh_render_before_after.jpg)

*The same thing the other way round: three segments rendered by ink-sdk from their meshes. Here Reader V3's default is
the blind map and Studio's default is the right one. (The windows differ slightly from the figure above because the same
rule is applied on a slightly different pixel grid.)*

## What to do

1. **Choose the side once per input and use it for every model.** For segments from the open-data catalog, a starting rule
   that held on all five labelled segments:

   ```bash
   # a surface volume from the bucket: forward, for Studio too
   ink-sdk infer -p studio@softloss-20261023 --surface-volume SEGMENT.zarr --pixel-um 9.362 --primary forward --out runs/studio

   # the catalog mesh, rendered by ink-sdk without an umbilicus: reverse, for Reader V3 and the others too
   ink-sdk infer -p ink_9um@reader-v3 --tifxyz MESH --ct CT.zarr --voxel-um 9.362 --primary reverse --out runs/reader_v3
   ```

   The four 9 µm readers also need `--villa` and `--python` (a villa checkout and its environment), as in our
   [run scripts](../runs/ink_side/run_volumes.sh). We rendered and inferred in two steps (`render`, then
   `infer --surface-volume`); the second command does both in one. The `forward` row was scored on volumes pooled from
   2.2–2.4 µm. For the bucket's native 9 µm volumes we checked the layer order (PHerc0009B, PHerc0500P2) and w058 below;
   mletic ([villa #1867](https://github.com/ScrollPrize/villa/issues/1867)) scored `ink_9um` on 14 native ones and found
   `forward` on all 14.

   Nothing has to be rerun if you already have results: ink-sdk saves both maps for these models,
   `probability.npy` (planes in stored order, "forward") and `probability_reverse.npy` (deepest first, "reverse").
2. **For a mesh you made yourself, open both maps.** Its normals may point the other way, and then so does the answer.
3. **If two models' defaults disagree on one input, one of them is the blind map.** Reader V3 and Studio always
   disagree by default.
4. **When you combine models, name the side.** `ink-sdk combine` takes `--side forward` by default, which was the
   blind side on all five mesh renders. `--side primary` (on ink-sdk main since 2026-12-26) would pair Reader V3's map with Studio's from the other side.

## Finding the side without labels

**Do not rely on the spread of the map alone.** A known shortcut is to keep the direction whose output separates more: the
mean of the pixels above 0.5 minus the mean of the rest. AndreasHad04
([villa #1867](https://github.com/ScrollPrize/villa/issues/1867)) reports it right in 57 of 70 cases, and Sartoshirelli
([villa #1946](https://github.com/ScrollPrize/villa/pull/1946)) in 60 of 60. We tried that rule and a simpler one, the
standard deviation of the map:

| segments | runs | larger separation is the ink side | larger standard deviation is the ink side |
|---|---|---|---|
| five labelled segments, surface volumes | 25 | 25 of 25 | 25 of 25 |
| the same five segments, mesh renders | 25 | 25 of 25 | 25 of 25 |
| PHerc1447 w058, team surface volume | 10 | **4 of 10** (3 if empty pixels are counted) | **0 of 10** |

Numbers: [`rules_and_offset.json`](../runs/ink_side/rules_and_offset.json). (Corrected 2026-12-28: an earlier version of
this page tested only the standard deviation and presented it as the rule of #1946.)

We did not score w058 against labels, although [public ones exist](https://huggingface.co/datasets/YoussefMoNader/ink-8um-pherc1447-surfaces)
(YoussefMoNader). Two things say its ink side is `forward`: the geometry (normals point inward and the team's
volume is a `--flip-normals` render, so layer 0 is the outer face, the side pscamillo's label test on w058 supports), and
the match with the team's published Reader V3 map (correlation 0.43–1.00
against 0.18–0.28 for the other side, for all ten checkpoints). With ink-sdk's own spread measure (p99 − p50), 3 of 10 are
right there. Models agree with each other within a segment, so the runs are not independent: counted by segment, the
shortcut fails on one of six. More models do not protect you.

**Geometry is the better basis, but it does not settle it yet.** `ink-sdk orient`
([pscamillo](https://github.com/LimeGS/ink-sdk/pull/1)) works out from the mesh and the CT which face of the sheet layer
0 is on, and for the `ink9um` models recommends the map that reads from the outer face to the inner one. We used
that rule for our prediction:

| mesh render | normals point (ink-sdk's `sheet_side`) | predicted ink side | measured, all five models |
|---|---|---|---|
| PHerc0841 w00 | inward | (known before) | `reverse` |
| PHerc0841 ag144 | inward | `reverse` | `reverse` |
| PHerc0841 ag174 | inward | `reverse` | `reverse` |
| PHerc0500P2 s1 | outward | `forward` | **`reverse`** |
| PHerc0009B ag055 | undecided | none | `reverse` |

- **On PHerc0500P2 s1 the rule gives the blind side.** The sheet bends weakly there (median 56 voxels over 1,000; 184–194
  on PHerc0841). Either the bend does not show which way is outward on this piece, or the rule does not hold for it; we
  did not find out which. alexxxmur had already reported the same for this fragment
  ([villa #1993](https://github.com/ScrollPrize/villa/pull/1993), 2026-10): a curvature hint was wrong on all 4 PHerc0500P2
  segments where it gave an answer, and the PR shows one wrap where the sheet curves the other way. ag144 and ag174 were
  close to a formality, because older renders of ours pointed the same way.
- **`orient` itself recommended nothing on any of the five renders.** It read the layer order correctly each time (slopes −0.93
  to −1.10), but its layer-to-CT correlation was 0.14–0.37, below its threshold of 0.5
  ([`orient_meshes.json`](../runs/ink_side/orient_meshes.json)). So it gave no wrong advice on s1, and no advice elsewhere.
- It has a rule for the `ink9um` adapter only. Studio read the same side as every `ink9um` checkpoint we ran on all
  11 inputs here, so whatever settles the side for them should settle it for Studio.

## The five models, on the right side

On the surface volumes: AUC inside the human labels' supervision mask (open ink labels, set 20260918), with 95 % intervals from a block
bootstrap (256 px blocks, 2,000 draws).

| model | 0841 w00 | 0841 ag144 | 0841 ag174 | 0009B ag055 | 0500P2 s1 |
|---|---|---|---|---|---|
| Reader V3 | 0.929 [0.90, 0.96] | 0.859 [0.80, 0.91] | 0.862 [0.81, 0.90] | 0.954 [0.94, 0.97] | 0.920 [0.89, 0.94] |
| Argus V3 | 0.934 [0.90, 0.96] | 0.861 [0.80, 0.91] | 0.861 [0.80, 0.91] | 0.958 [0.94, 0.97] | 0.923 [0.89, 0.95] |
| Rectina m4 | 0.941 [0.91, 0.96] | 0.860 [0.81, 0.91] | 0.869 [0.81, 0.91] | 0.963 [0.95, 0.98] | 0.920 [0.89, 0.94] |
| Reader V4 | 0.904 [0.87, 0.94] | 0.846 [0.79, 0.90] | 0.846 [0.79, 0.89] | 0.947 [0.93, 0.96] | 0.900 [0.87, 0.93] |
| Studio | 0.964 [0.95, 0.98] ⚠ | 0.888 [0.84, 0.93] ⚠ | 0.870 [0.82, 0.91] ⚠ | 0.961 [0.95, 0.97] ⚠ | 0.948 [0.93, 0.97] ⚠ |

![All five models on three scrolls, ink side](../runs/ink_side/five_models_ink_side.jpg)

**⚠ Studio's row is not a held-out score.** Its published training data
([`data.json` and `mixture.json`](https://github.com/priyankaranke/vesuvius-studio-multiscroll-cpt)) contain
PHerc0009B `20250919125754`, which is this ag055 segment, and PHerc0841 labels named `841-w00`, `841-expanded-w00` and
many other PHerc0841 surfaces. For PHerc0500P2 they list 18 other segments and one entry without an id, so s1 is
unresolved. Whether ag144 and ag174 are among the PHerc0841 surfaces is not established by id.

For the other four models:

- **PHerc0841:** Rectina's card keeps it as a control scroll, and Argus's says it was never used for training or
  selection. It is not in the training list embedded in Reader V3's weights, which is also Reader V4's corpus
  according to its card. But Reader V3 (and so Argus, fine-tuned from it) started from weights that were never
  published, and Reader V4 was trained from scratch on that corpus, which its card does not list segment by segment. ink-sdk's registry therefore says
  "held out" for Rectina only and "unknown" for the other three, and we do not claim more.
- **PHerc0009B and PHerc0500P2:** these two segments are not in the lists embedded in Reader V3's and Rectina's
  weights, but other segments of both scrolls are. Read those columns as "new segment, familiar scroll".

What the table supports:

- Reader V3, Argus V3 and Rectina m4 are close on the surface volumes: the largest gap on any segment is 0.012 (on the
  mesh renders it reaches 0.03). Rectina is ahead of
  Reader V3 beyond its interval on two of five segments (w00 +0.012, ag055 +0.009); Argus on one (ag055 +0.005).
- Reader V4 is below Reader V3 on all five, beyond the interval on two (w00 −0.025, 0500P2 −0.020). Its card reports
  parity with V3 on its own held-out windows; these are different segments.
- Choosing the wrong side costs 0.18–0.47 AUC. Choosing another of these models costs about 0.06 at most. **Settle the side
  before comparing models.**

The training lists behind this table are in ink-sdk's training-overlap registry since 2026-12-23
([#72](https://github.com/LimeGS/ink-sdk/pull/72), by dlescano). We supplied the lists
(Reader V3's 99 entries from its weights, Argus's 70 from its published code and the reader-v2-labels manifest, Studio's
116 rows from its published training data), and dlescano checked them. The registry records Reader V3's 99, which include
Argus's 70, and the 70 Studio ids that are in the open-data bucket. The receipt
of every `ink-sdk infer` run now records whether the segment is known to be in the model's training data.

## Reproduce

```bash
python tools/prepare_open_label_segments.py --help    # labels + pooled 9 µm surface volumes from the open-data bucket
bash runs/ink_side/run_volumes.sh                     # 5 models x 5 segments, about 34 min on an RTX 5090
bash runs/ink_side/run_mesh_w00.sh                    # the same models on ink-sdk's own render of w00
bash runs/ink_side/run_render_meshes.sh               # CT near the four other meshes (about 15 GB), then ink-sdk render
bash runs/ink_side/run_mesh_renders.sh ag144 s1 ag174 ag055
python tools/ink_side_check.py score  --out runs/ink_side/scores.json
python tools/ink_side_check.py figure --out runs/ink_side
python runs/ink_side/check_rules_and_offset.py        # the two label-free rules, and the label offset on mesh renders
```

The shell scripts hold our local paths; change them at the top. The runs used ink-sdk main
[`b33bdba`](https://github.com/LimeGS/ink-sdk/commit/b33bdba); the defaults are the same on `74a8217` (2026-12-26).
The probability maps are too large to publish here (about 15 GB); `scores.json` has every number and each checkpoint's
sha256.

Checks: the 50 surface-volume AUCs were computed twice, by a rank formula and by scikit-learn, and agree to four
decimals. On w00, Reader V3's 0.929 matches our earlier 0.930 from another inference path
([docs/35](35_paris4_3d_ink_9um_finetune.md)).

## Limits

- This is not a new way to find the side without labels. For catalog segments the two rows of the first table were right
  every time; for your own mesh you still have to look at both maps.
- "Mesh render" here means ink-sdk without an umbilicus and with the default `--normal auto`. With an umbilicus ink-sdk orients
  the stack itself; we did not test that path.
- Five segments of three scrolls, three of them from PHerc0841.
- On the mesh renders the labels sit about 4–8 px off the letters, the known offset of labels moved between canvases
  ([docs/33](33_label_offset_9um.md)). Moving the labels back by 4–7 px changes the ink-side AUCs by −0.004 to +0.009; the ink side stays the same in
  25 of 25 runs for every shift tried, up to 10 px either way
  ([`rules_and_offset.json`](../runs/ink_side/rules_and_offset.json)).
- Studio here is `studio@softloss-20261023`. `studio@jeff-0846a-sub8`, which defaults to `forward`, was not tested.
- w058 is judged against a published map, the geometry and pscamillo's label test on another render, not against labels
  on our maps.
- The surface volumes are the team's 2.2–2.4 µm renders pooled to about 9 µm (21 layers), not native 9 µm renders.
- AUC measures ranking of labelled pixels, not legibility. We make no reading here.
- `orient` was run against local copies of the CT within ±24 voxels of each surface. We did not look into why its
  correlations are low.

## Prior work and credits

- **That the side follows from the render was already shown for `ink_9um` by AndreasHad04 and liliandevarieux**
  ([villa #1867](https://github.com/ScrollPrize/villa/issues/1867), 2026-09-23): the same three PHerc0841 segments need
  `reverse` as label-bucket renders and `forward` as published surface volumes. nerln
  ([villa #1648](https://github.com/ScrollPrize/villa/issues/1648), 2026-08-29) had shown that a wrong order fails silently,
  and Bullo27's [`auto_order.py`](https://github.com/Bullo27/v8in-12gb) (2026-10) derives the order from the mesh and the
  scroll axis.
- **That Studio and Reader V3 read the same side was shown on PHerc0211 by CodeFleck**
  ([villa #2629](https://github.com/ScrollPrize/villa/pull/2629), first version, 2026-11-21): correlation with the published
  ink map 0.842 against 0.015 for Studio and 0.688 against 0.020 for Reader V3.
- pscamillo ([ink-sdk #1](https://github.com/LimeGS/ink-sdk/pull/1), 2026-10-24) showed it inside ink-sdk: on an unflipped render of w058 the default `forward`
  map is the blind one (label AUC 0.467 against 0.757), and the rule "read from the outer face to the inner face" held for
  36 of 36 pre-registered (segment, model) pairs on PHerc0139, PHerc0814 and PHerc1667. `ink-sdk orient` is that check.
- That one direction is blind was also known: ink-sdk's README shows it for Reader V3 on w00, the Argus V3 card
  gives 0.512 for w00 reversed, Sartoshirelli measured the cost for `ink_9um`, and our
  [docs/32](32_segment_ink_vc3d.md) did for Reader V3 and noted that direction matters more than the checkpoint. New here: because
  ink-sdk's defaults for the two families are opposite, one of them opened on the blind map on both kinds of input; what that costs, measured and
  shown for five models on three scrolls; and w058, where both spread rules fail.
- **Two tools published shortly before this page make the same point for other inputs.** GANavyVet's
  [vesuvius_depth_order_toolkit](https://github.com/GANavyVet/vesuvius_depth_order_toolkit) (2026-12-24 UTC) shows that
  the default layer order hides the ink for `ink-8um-v8in` on three PHerc1447 windings, and tests both orders on one crop
  against a reference map or labels.
  sanhe's [atlas15k-recto](https://github.com/sanhe/vesuvius-tools/tree/main/atlas15k-recto) (2026-12-25 UTC) finds the
  mirrored grids in ATLAS-15k from geometry; turning 108 of them raised Reader V4's mean AUC from 0.563 to 0.746 against
  another model's map. It also warns that the amount of predicted ink is a poor guide to the side.
- The Argus V3 card already lists Argus V3 and Reader V3 on the three PHerc0841 segments, on native renders
  (0.924 / 0.913 on w00), and on pooled 2.4 µm renders of w00 (0.944 / 0.929). Ours are an independent run on
  pooled 2.4 µm volumes (0.934 / 0.929 on w00).
- Studio's author checked depth order before training and found the stored order better on every row of that data,
  which agrees with our surface-volume result.
- Models: Reader V3 and V4 (KLAVIS, Domenico Russo, MIT), Argus V3 (ruiconte, MIT), Rectina m4 (evilaliv3, MIT),
  Studio (Priyank Aranke, code MIT, weights CC BY-NC 4.0). Tool: ink-sdk (LimeGS, pscamillo and contributors).
- Labels, surface volumes and CT: Vesuvius Challenge open data.

AI disclosure: run and written with Claude (Anthropic) via Claude Code; the project owner decided what to run and publish.
