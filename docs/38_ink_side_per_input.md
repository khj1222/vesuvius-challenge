# 38 — Pick the ink side per input, not per model: five public 9 µm readers, before and after

**Status: measurement on public data, 2026-12-15 and 2026-12-26. Not pre-registered:** the model table was made
first, for another question, and the direction problem was noticed in it. Code:
[`tools/ink_side_check.py`](../tools/ink_side_check.py). Evidence: [`runs/ink_side/`](../runs/ink_side).

## In short

An ink model reads a rendered stack in one of two depth orders. In one it sees the letters, in the other it is
nearly blind. [ink-sdk](https://github.com/LimeGS/ink-sdk), the tool that runs most public ink models, computes
both maps and presents one of them as the result (`primary`, `preview.tif`). Which one is fixed **per model**.

On our runs the correct one depends on **the input**, and is the same for every model:

| input | side that shows ink, all five models | Reader V3, Argus V3, Rectina m4, Reader V4: default `forward` | Studio: default `reverse` |
|---|---|---|---|
| open-data surface volume (5 labelled segments, 3 scrolls) | `forward`, 25 of 25 runs | right | **wrong** (AUC 0.49–0.65 instead of 0.87–0.96) |
| stack ink-sdk rendered from the mesh, no umbilicus (PHerc0841 w00) | `reverse`, 5 of 5 runs | **wrong** (AUC 0.50–0.53 instead of 0.90–0.92) | right |

So on either kind of input, one family's default map is the blind one. If you only open the default map, a
readable segment looks empty.

![Studio on three scrolls: default map against the ink side](../runs/ink_side/team_volumes_before_after.jpg)

*Open-data surface volumes of three scrolls. The "before" and "after" maps come from the same run and the same
weights; only the map you open differs. Each window is the 1000 × 1000 px window with the most labelled ink (a rule,
not a pick by eye). All maps are drawn on the same 0–1 scale. The AUCs are for the whole segment, not the window.*

![Reader V3 on a mesh render of PHerc0841 w00: default map against the ink side](../runs/ink_side/mesh_render_before_after.jpg)

*The same thing the other way round: PHerc0841 w00, rendered by ink-sdk from the mesh. Here Reader V3's default is the
blind map and Studio's default is the right one.*

## What to do

1. **Choose the side once per input and use it for every model.** In ink-sdk:

   ```bash
   # a surface volume from the open-data bucket: forward, for Studio too
   ink-sdk infer -p studio@softloss-20261023 --surface-volume SEGMENT.zarr --pixel-um 9.362 --primary forward --out runs/studio

   # a stack rendered from a mesh without an umbilicus: the side is not known in advance; open both maps
   #   runs/NAME/probability.npy          planes in stored order ("forward")
   #   runs/NAME/probability_reverse.npy  planes deepest first ("reverse")
   ```

   Nothing has to be rerun: ink-sdk saves both maps in every run above.
2. **If two models' defaults disagree on one input, one of them is the blind map.** Reader V3 and Studio always
   disagree by default.
3. **When you combine models, name the side.** `ink-sdk combine` takes `--side forward` by default, which is the
   blind side on our mesh render. `--side primary` would pair Reader V3's map with Studio's from the other side.

## Finding the side without labels

**Do not rely on the spread of the map alone.** A known shortcut is to keep the direction whose output separates more
(Sartoshirelli, [villa #1946](https://github.com/ScrollPrize/villa/pull/1946): right in 60 of 60 cases). Taking the
standard deviation of the map as the spread:

| segments | runs | larger spread is the ink side |
|---|---|---|
| five labelled surface volumes | 25 | 25 of 25 |
| PHerc0841 w00, mesh render | 5 | 5 of 5 |
| PHerc1447 w058, team surface volume | 10 | **0 of 10** |

w058 has no labels; its ink side is the one that matches the team's published Reader V3 map (correlation 0.43–1.00
against 0.18–0.28 for the other side, for all ten checkpoints). With ink-sdk's own spread measure (p99 − p50), 3 of 10 are
right there. Models agree with each other within a segment, so the runs are not independent: counted by segment, the
shortcut fails on one of six. More models do not protect you.

**Geometry is the better basis, with two gaps today.** `ink-sdk orient`
([pscamillo](https://github.com/LimeGS/ink-sdk/pull/1)) works out from the mesh and the CT which face of the sheet
layer 0 is on. On w00 it measured the two stacks correctly as opposite (slopes −1.00 and +1.00 voxels per layer), and
with its rule both point to the side the labels confirm. But:

- its layer-to-CT correlation was 0.37 and 0.34, below its threshold of 0.5, so it reported "undetermined" and
  recommended nothing ([`orient_w00.json`](../runs/ink_side/orient_w00.json));
- it has a calibrated rule for the `ink9um` adapter only. For Studio it recommends nothing, and a report made for
  `ink9um` is not applied to Studio.

Studio read the same side as every `ink9um` checkpoint we ran, on all seven inputs here, so our data support using the
same rule for both adapters.

## The five models, on the right side

AUC inside the human labels' supervision mask (open ink labels, set 20260918), with 95 % intervals from a block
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
  published. ink-sdk's registry therefore says "held out" for Rectina only and "unknown" for the other three, and
  we do not claim more.
- **PHerc0009B and PHerc0500P2:** these two segments are not in the lists embedded in Reader V3's and Rectina's
  weights, but other segments of both scrolls are. Read those columns as "new segment, familiar scroll".

What the table supports:

- Reader V3, Argus V3 and Rectina m4 are close: the largest gap on any segment is 0.012. Rectina is ahead of
  Reader V3 beyond its interval on two of five segments (w00 +0.012, ag055 +0.009); Argus on one (ag055 +0.005).
- Reader V4 is below Reader V3 on all five, beyond the interval on two (w00 −0.025, 0500P2 −0.020). Its card reports
  parity with V3 on its own held-out windows; these are different segments.
- Choosing the wrong side costs 0.18–0.47 AUC. Choosing another of these models costs at most 0.06. **Settle the side
  before comparing models.**

The training lists behind this table are in ink-sdk's training-overlap registry since 2026-12-23
([#72](https://github.com/LimeGS/ink-sdk/pull/72), by dlescano). We supplied the lists
(Reader V3's 99 segments and Argus's 70 from the checkpoints, Studio's 116 rows from its published training data), and
dlescano checked them and added what was missing. The receipt
of every `ink-sdk infer` run now records whether the segment is known to be in the model's training data.

## Reproduce

```bash
python tools/prepare_open_label_segments.py --help    # labels + pooled 9 µm surface volumes from the open-data bucket
bash runs/ink_side/run_volumes.sh                     # 5 models x 5 segments, about 34 min on an RTX 5090
bash runs/ink_side/run_mesh_w00.sh                    # the same models on ink-sdk's own render of w00
python tools/ink_side_check.py score  --out runs/ink_side/scores.json
python tools/ink_side_check.py figure --out runs/ink_side
```

The shell scripts hold our local paths; change them at the top. The runs used ink-sdk main
[`b33bdba`](https://github.com/LimeGS/ink-sdk/commit/b33bdba); the defaults are the same on `74a8217` (2026-12-26).
The probability maps are too large to publish here (about 7 GB); `scores.json` has every number and each checkpoint's
sha256.

Checks: the 50 surface-volume AUCs were computed twice, by a rank formula and by scikit-learn, and agree to four
decimals. On w00, Reader V3's 0.929 matches our earlier 0.930 from another inference path
([docs/35](35_paris4_3d_ink_9um_finetune.md)).

## Limits

- This is not a new way to find the side without labels. For open-data surface volumes the answer was `forward` every
  time; for your own mesh render you still have to look at both maps or check the geometry.
- The mesh-render side is one segment without an umbilicus. The side depends on how that mesh's normals point, so
  "reverse" is not a rule for all meshes. With an umbilicus ink-sdk orients the stack; we did not test that path.
- Three scrolls with labels, and two of them have one segment each. w058 is judged against a published map, not labels.
- The surface volumes are the team's 2.2–2.4 µm renders pooled to about 9 µm (21 layers), not native 9 µm renders.
- AUC measures ranking of labelled pixels, not legibility. We make no reading here.
- `orient` was run on w00 only, against a local copy of the CT within ±24 voxels of the surface.

## Prior work and credits

- That one direction is blind was already known: ink-sdk's README shows it for Reader V3 on w00, the Argus V3 card
  gives 0.512 for w00 reversed, Sartoshirelli measured the cost for `ink_9um`, and our
  [docs/32](32_segment_ink_vc3d.md) did for Reader V3 and noted that direction matters more than the checkpoint. New here: the default differs by model while the right side is set
  by the input, on both kinds of input; and the case where the spread shortcut fails.
- The Argus V3 card already lists Argus V3 and Reader V3 on the three PHerc0841 segments, on native renders
  (0.924 / 0.913 on w00). Our numbers are an independent run on pooled 2.4 µm volumes.
- Studio's author checked depth order before training and found the stored order better on every row of that data,
  which agrees with our surface-volume result.
- Models: Reader V3 and V4 (KLAVIS, Domenico Russo, MIT), Argus V3 (ruiconte, MIT), Rectina m4 (evilaliv3, MIT),
  Studio (Priyank Aranke, code MIT, weights CC BY-NC 4.0). Tool: ink-sdk (LimeGS, pscamillo and contributors).
- Labels, surface volumes and CT: Vesuvius Challenge open data.

AI disclosure: run and written with Claude (Anthropic) via Claude Code; the project owner decided what to run and publish.
