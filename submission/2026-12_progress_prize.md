# December 2026 Progress Prize — submission package

**Form:** https://docs.google.com/forms/d/e/1FAIpQLSf79zOCx905RYLP0LnlKZpOrlQfCu1oI7hApFwiQAPDJSwiew/viewform
("December 2026 Progress Prizes", from https://scrollprize.org/prizes; the form URL is round-specific.)
**Deadline:** 2026-12-31 23:59 Pacific = 2027-01-01 16:59 KST.
**Status:** submitted 2026-12-28 13:31 KST. The Google Forms receipt matches this file in all five answers; fields 4
and 5 are identical character for character. Hashes (body + one newline, sha256): field 4 1,747 characters `351060de`, field 5 4,294 characters `e5f5f26d`.

## Form answers

**Your full name**
```
Hyojun Kwon
```

**Team description**
```
Individual submission — no team.
```

**Discord display name**
```
jamiolrangmalrang4936
```

**4. URL of your open source / publicly available contribution**
```
Pick the ink side per input, not per model (before/after images on three scrolls, commands, scores): https://github.com/khj1222/vesuvius-challenge/blob/main/docs/38_ink_side_per_input.md
  Before/after, Studio on PHerc0841, PHerc0009B and PHerc0500P2: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/team_volumes_before_after.jpg
  Before/after, Reader V3 on mesh renders of the same three scrolls: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/mesh_render_before_after.jpg
  Five public models side by side: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/five_models_ink_side.jpg
  Script and raw numbers: https://github.com/khj1222/vesuvius-challenge/blob/main/tools/ink_side_check.py , https://github.com/khj1222/vesuvius-challenge/tree/main/runs/ink_side
  Proposed to ink-sdk (a console note and a README table, posted 2026-12-26): https://github.com/LimeGS/ink-sdk/issues/80
Training lists of Reader V3, Argus and Studio, read from public weights, code and training data and used in ink-sdk's training-overlap registry (merged 2026-12-23): https://github.com/LimeGS/ink-sdk/pull/72
  My comments with the findings and the lists: https://github.com/LimeGS/ink-sdk/pull/72#issuecomment-7885096141 , https://github.com/LimeGS/ink-sdk/pull/72#issuecomment-7944923593
ink-sdk on Windows: crash report and test of the fix (merged 2026-12-10): https://github.com/LimeGS/ink-sdk/issues/43 , https://github.com/LimeGS/ink-sdk/pull/44#issuecomment-7251668881
Models used: Reader V3 and V4 (KLAVIS), Argus V3 (ruiconte), Rectina m4 (evilaliv3), Studio (Priyank Aranke), all run through https://github.com/LimeGS/ink-sdk
Repository (MIT): https://github.com/khj1222/vesuvius-challenge
```

**5. What is your contribution?**
```
ink-sdk, a tool that runs many public ink models, saves two maps per run, one for each depth order of the
layers. One shows the letters, the other is nearly blind. It presents one of them as the result, fixed per
model. On five labelled segments from three scrolls, the right one depended on how the segment was rendered,
not on the model. So on either kind of input, one model family opens on its blind map: Studio on the
open-data volumes (AUC 0.49-0.65, while the other map of the same run scores 0.87-0.96), and the four 9 µm
readers on ink-sdk's own renders (0.50-0.64, against 0.81-0.95).

(1) Which scroll data

The five segments with open human ink labels: PHerc0841 w00, ag144 and ag174, PHerc0009B ag055 and
PHerc0500P2 s1, each in two forms: the open-data surface volume (2.2-2.4 µm, pooled to about 9 µm), and
ink-sdk's own render of the catalog mesh. Also PHerc1447 w058. Models: Reader V3, Argus V3, Rectina m4,
Reader V4 and Studio. Inputs are OME-Zarr volumes and tifxyz meshes; my code and docs are MIT.

(2) How it raises the chance of reading these scrolls or others

Without labels, a blind map looks like a segment without ink and may be dropped. All five models saw ink in
the "forward" map of the surface volumes (25 of 25 runs) and in the "reverse" map of the mesh renders (25 of
25), but Studio always opens on "reverse" and the readers on "forward". The wrong side costs 0.18-0.47 AUC;
choosing another of these five models costs about 0.06 at most. So settle the side first, once per input,
and use it for every model.

(3) What it enables that was not possible before

- A starting rule that held on all five labelled segments, with the commands: "forward" on the bucket's
  surface volumes, "reverse" on ink-sdk's own mesh render. Old results need no rerun: ink-sdk saves both maps.
- Two warnings on choosing the side without labels. Keeping the map with the larger standard deviation is
  right on the five labelled segments but wrong on PHerc1447 w058 for all ten checkpoints I ran. The known
  separation rule (right in 57 of 70 cases in villa #1867, 60 of 60 in #1946) picks the right side there for
  only 3 or 4 of the ten. And the geometric rule (read from the outer face to the inner face) gave the blind
  side on PHerc0500P2 s1.
- Knowing whether a score can be called held out. I listed the training segments of Reader V3 (99 entries,
  from its public weights), Argus (70, from its published code and label set) and Studio (116 rows, from its
  published training data). dlescano checked them, and ink-sdk's registry now records those it can match
  (#72, merged 2026-12-23).

(4) Evidence

- Before/after images on three scrolls for both kinds of input, each window chosen by a fixed rule (most
  labelled ink).
- AUC with block-bootstrap intervals for 50 runs. The two directions' intervals never overlap.
- For four of the mesh renders I wrote the prediction down before rendering (not posted in advance). It held
  on two, as older renders of mine already suggested, was wrong on PHerc0500P2 s1, and I made none for
  PHerc0009B.
- I reported ink-sdk's Windows crash (#43) and tested the fix (#44) on real data before its merge on
  2026-12-10.

Prior work and limits. Others showed before me that the right side follows from the render: AndreasHad04 and
liliandevarieux (villa #1867) and pscamillo (ink-sdk #1). CodeFleck (villa #2629) showed on PHerc0211 that
Studio and Reader V3 read the same side, and alexxxmur (villa #1993) that curvature misleads on PHerc0500P2.
GANavyVet's vesuvius_depth_order_toolkit and sanhe's atlas15k-recto, published just before mine, also show
the wrong order hiding ink. What I add: because ink-sdk's defaults for the two model families are opposite,
one family opened on its blind map on both kinds of input; what that costs for five models on three scrolls;
and the w058 case. Studio trained on PHerc0841 and PHerc0009B, including the ag055 segment, so its scores are not held out and I do
not rank it above the others. For your own mesh, look at both maps. Renders with an umbilicus were not
tested. I did not score w058 against its public labels; its side comes from pscamillo's label test, the
geometry and the team's published map. Run and written with Claude (Anthropic); I decided what to run and
publish.
```

**Terms and Conditions:** to be read and accepted by the user on the form.

## Not claimed here

- villa #3147 (VC3D Ink Detection panel): the same work was in the November submission S1.
- docs/32's two-model direction table: November S1. docs/38 credits it.

## Checklist

- [x] Live form checked 2026-12-26: same five questions as November.
- [x] First version published 2026-12-26 (`cc0eb3f`); all 13 field-4 links returned 200.
- [x] Version with four more mesh renders published 2026-12-26 (`754a7b9`); all 13 field-4 links returned 200.
- [x] ink-sdk #80 posted 2026-12-26 and added to field 4.
- [x] 2026-12-27: two similar tools published just before docs/38 added to the prior work (field 5 and docs/38);
  field 4 unchanged.
- [x] 2026-12-28: full recheck from the raw maps and the cited sources. All AUCs reproduced. Fixed: the 60-of-60 rule was
  not the one tested, the source of the Argus list, and missing credit to earlier work (field 5 and docs/38).
- [x] Corrected version published 2026-12-28 (`ced095a`); all links returned 200.
- [x] User pasted the fenced answers, accepted the Terms and submitted (2026-12-28 13:31 KST).
- [x] Receipt e-mail compared with this file (2026-12-28): identical, hashes `351060de` and `e5f5f26d`.
