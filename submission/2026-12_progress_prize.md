# December 2026 Progress Prize — submission package

**Form:** https://docs.google.com/forms/d/e/1FAIpQLSf79zOCx905RYLP0LnlKZpOrlQfCu1oI7hApFwiQAPDJSwiew/viewform
("December 2026 Progress Prizes", from https://scrollprize.org/prizes; the form URL is round-specific.)
**Deadline:** 2026-12-31 23:59 Pacific = 2027-01-01 16:59 KST.
**Status:** DRAFT, not submitted. Hashes (body + one newline, sha256): field 4 1,734 characters `8fcffdf0`, field 5 3,996 characters `908ece4c`.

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
https://github.com/khj1222/vesuvius-challenge
Pick the ink side per input, not per model (before/after images on three scrolls, commands, scores): https://github.com/khj1222/vesuvius-challenge/blob/main/docs/38_ink_side_per_input.md
  Before/after, Studio on PHerc0841, PHerc0009B and PHerc0500P2: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/team_volumes_before_after.jpg
  Before/after, Reader V3 on mesh renders of the same three scrolls: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/mesh_render_before_after.jpg
  Five public models side by side: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/five_models_ink_side.jpg
  Script and raw numbers: https://github.com/khj1222/vesuvius-challenge/blob/main/tools/ink_side_check.py , https://github.com/khj1222/vesuvius-challenge/tree/main/runs/ink_side
  Proposed to ink-sdk (a console note and a README table, posted 2026-12-26): https://github.com/LimeGS/ink-sdk/issues/80
Training lists of Reader V3, Argus and Studio, read from the checkpoints and published training data and used in ink-sdk's training-overlap registry (merged 2026-12-23): https://github.com/LimeGS/ink-sdk/pull/72
  My comments with the findings and the lists: https://github.com/LimeGS/ink-sdk/pull/72#issuecomment-7885096141 , https://github.com/LimeGS/ink-sdk/pull/72#issuecomment-7944923593
ink-sdk on Windows: crash report and test of the fix (merged 2026-12-10): https://github.com/LimeGS/ink-sdk/issues/43 , https://github.com/LimeGS/ink-sdk/pull/44#issuecomment-7251668881
Models used: Reader V3 and V4 (KLAVIS), Argus V3 (ruiconte), Rectina m4 (evilaliv3), Studio (Priyank Aranke), all run through https://github.com/LimeGS/ink-sdk
```

**5. What is your contribution?**
```
An ink model reads a rendered stack in one of two depth orders: in one it sees the letters, in the other
it is nearly blind. ink-sdk, the tool that runs most public ink models, computes both maps but presents
one as the result, fixed per model. I show on three scrolls that the right one depends on how the segment
was rendered, not on the model, so for one model family the map you open first is always the blind one.

(1) Which scroll data

The five segments with open human ink labels: PHerc0841 w00, ag144 and ag174, PHerc0009B ag055 and
PHerc0500P2 s1, each in two forms: the open-data surface volume, and ink-sdk's own render of the catalog
mesh. Also PHerc1447 w058. Models: Reader V3, Argus V3, Rectina m4, Reader V4 and Studio.

(2) How it raises the chance of reading these scrolls or others

Without labels, a blind map looks like a segment without ink and may be dropped. With default settings
that happens on all five segments:
- Surface volumes: all five models see ink in the "forward" map (25 of 25 runs), but Studio's default is
  "reverse". Its default map scores AUC 0.49-0.65; the other map from the same run scores 0.87-0.96.
- Mesh renders: all five see ink in "reverse" (25 of 25 runs), but the four 9 µm readers default to
  "forward": AUC 0.50-0.64, against 0.81-0.95 for the other map.

The wrong side costs 0.18-0.47 AUC. Choosing another of these five models costs at most 0.06. So settle
the side first, once per input, and use it for every model.

(3) What it enables that was not possible before

- A rule for catalog segments, with the commands: "forward" on the bucket's surface volumes, "reverse" on
  ink-sdk's own mesh render, for any of these models. Old results need no rerun: ink-sdk saves both
  maps.
- Two warnings on choosing the side without labels. Keeping the map whose values spread more, reported
  right in 60 of 60 cases, is right on the five labelled segments but wrong on PHerc1447 w058 for all ten
  checkpoints I ran. And the geometric rule (read from the outer face to the inner face) gave the blind
  side on PHerc0500P2 s1. ink-sdk's own, stricter check made no
  recommendation on any of the five renders.
- Knowing whether a score can be called held out. I extracted the training lists from the public weights
  (Reader V3's 99 segments, Argus's 70) and from Studio's published training data (116 rows). dlescano
  checked them and ink-sdk now uses them (#72, merged 2026-12-23): each run's receipt says whether the
  segment is known to be in the model's training data.

(4) Evidence

- Before/after images on three scrolls for both kinds of input, each window chosen by a fixed rule (most
  labelled ink).
- AUC with block-bootstrap intervals for 50 runs. The two directions' intervals never overlap.
- For four of the mesh renders I wrote the prediction down before rendering (not posted in advance). It
  held on two, was wrong on PHerc0500P2 s1, and I made none for PHerc0009B.
- I reported ink-sdk's Windows crash (#43) and tested the fix (#44) on real data before its merge on
  2026-12-10.

Prior work and limits. pscamillo showed before me that the right side follows from the render for the 9 µm
readers (ink-sdk #1, on PHerc1447 w058). Two tools published just before mine also show the wrong order
hiding ink: GANavyVet's vesuvius_depth_order_toolkit (PHerc1447) and sanhe's atlas15k-recto (ATLAS-15k
grids), which also warns against judging by ink amount. What I add is that Studio follows the same side
while its default is the opposite, what the wrong default costs on three scrolls, and where the two
label-free rules fail. Studio trained on PHerc0841 and PHerc0009B, including the ag055 segment, so its
scores are not held out and I do not rank it above the others. For your own mesh, look at both maps.
Renders with an umbilicus were not tested. PHerc1447 w058 has no labels here; its side comes from the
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
- [ ] User reads fields 4 and 5 once.
- [ ] User pastes the fenced answers, accepts the Terms, submits.
- [ ] Receipt compared with this file; mark it submitted.
