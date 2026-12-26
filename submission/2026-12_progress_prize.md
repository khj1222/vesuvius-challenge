# December 2026 Progress Prize — submission package

**Form:** https://docs.google.com/forms/d/e/1FAIpQLSf79zOCx905RYLP0LnlKZpOrlQfCu1oI7hApFwiQAPDJSwiew/viewform
("December 2026 Progress Prizes", from https://scrollprize.org/prizes; the form URL is round-specific.)
**Deadline:** 2026-12-31 23:59 Pacific = 2027-01-01 16:59 KST.
**Status:** DRAFT, not submitted. Hashes (body + one newline, sha256): field 4 1,587 characters `da6609d8`, field 5 3,904 characters `05aa8bfb`.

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
  Before/after, Reader V3 on a mesh render: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/mesh_render_before_after.jpg
  Five public models side by side: https://github.com/khj1222/vesuvius-challenge/blob/main/runs/ink_side/five_models_ink_side.jpg
  Script and raw numbers: https://github.com/khj1222/vesuvius-challenge/blob/main/tools/ink_side_check.py , https://github.com/khj1222/vesuvius-challenge/tree/main/runs/ink_side
Training lists of Reader V3, Argus and Studio, read from the checkpoints and published training data and used in ink-sdk's training-overlap registry (merged 2026-12-23): https://github.com/LimeGS/ink-sdk/pull/72
  My comments with the findings and the lists: https://github.com/LimeGS/ink-sdk/pull/72#issuecomment-7885096141 , https://github.com/LimeGS/ink-sdk/pull/72#issuecomment-7944923593
ink-sdk on Windows: crash report and test of the fix (merged 2026-12-10): https://github.com/LimeGS/ink-sdk/issues/43 , https://github.com/LimeGS/ink-sdk/pull/44#issuecomment-7251668881
Models used: Reader V3 and V4 (KLAVIS), Argus V3 (ruiconte), Rectina m4 (evilaliv3), Studio (Priyank Aranke), all run through https://github.com/LimeGS/ink-sdk
```

**5. What is your contribution?**
```
An ink model reads a rendered stack in one of two depth orders: in one it sees the letters, in the other
it is nearly blind. ink-sdk, the tool that runs most public ink models, computes both maps but presents
one as the result, fixed per model. I show that the right one depends on the input instead, so for one
model family the map you open first is the blind one, and I show what to do about it.

(1) Which scroll data

The five segments with open human ink labels: PHerc0841 w00, ag144 and ag174, PHerc0009B ag055 and
PHerc0500P2 s1. Also ink-sdk's own render of the PHerc0841 w00 mesh, and the public PHerc1447 w058
segment. Models: Reader V3, Argus V3, Rectina m4, Reader V4 and Studio.

(2) How it raises the chance of reading these scrolls or others

On a new scroll there are no labels, so a blind map looks like a segment without ink and may be dropped.
That happens with default settings:
- On the open-data surface volumes all five models see ink in the "forward" map (25 of 25 runs), but
  Studio's default is "reverse". Its default map scores AUC 0.49-0.65; the other map from the same run
  scores 0.87-0.96, with letters plainly visible.
- On the stack ink-sdk rendered from the w00 mesh it is the other way round: all five see ink in
  "reverse" and the four Reader-type models default to "forward" (AUC 0.50-0.53 instead of 0.90-0.92).

The wrong side costs 0.18-0.47 AUC. Choosing another of these five models costs at most 0.06. So the
side should be settled first, once per input, and then used for every model.

(3) What it enables that was not possible before

- A simple rule and the commands for it. Nothing has to be rerun, because ink-sdk saves both maps.
- A warning about a shortcut in use. Keeping the map whose values spread more has been reported right in
  60 of 60 cases. It is right on all five labelled segments, but on PHerc1447 w058 it is wrong for all ten
  checkpoints I ran. Models agree with each other within a segment, so running more models does not help.
- Evidence that ink-sdk's geometric check (`ink-sdk orient`), which has no rule for Studio, could use the
  rule it already has for the 9 µm readers: Studio read the same side as all of them on all seven inputs.
- Knowing whether a score can be called held out. I extracted the training lists from the public weights
  (Reader V3's 99 segments, Argus's 70) and from Studio's published training data (116 rows). dlescano
  checked them and ink-sdk now uses them: each run's
  receipt says whether the segment is known to be in the model's training data.

(4) Evidence

- Before/after images on three scrolls, each window chosen by a fixed rule (most labelled ink), all maps
  on one 0-1 scale.
- AUC with block-bootstrap intervals for five models on five segments, both directions. The 50 values were
  computed twice with different code and agree to four decimals.
- ink-sdk #72 was merged on 2026-12-23 with the lists. The Windows crash I reported (#43) was fixed in #44,
  which I tested on real data before it was merged on 2026-12-10.

Limits. This is not a new way to find the side without labels: on open-data surface volumes it was
"forward" every time, but for your own mesh render you still have to look at both maps or check the
geometry. Studio trained on PHerc0841 and PHerc0009B, including the ag055 segment itself, so its scores are
not held out and I do not rank it above the others. The mesh-render result is one segment, without an
umbilicus. PHerc1447 w058 has no labels; I judged its side against the team's published map. That one
direction is blind was known before (ink-sdk's README shows it for Reader V3, and my November submission
mentioned it for two models). What I add is the mismatch between defaults and inputs, across five models,
and the failure of the shortcut. The study was not pre-registered. Run and written with Claude (Anthropic);
I decided what to run and publish.
```

**Terms and Conditions:** to be read and accepted by the user on the form.

## Not claimed here

- villa #3147 (VC3D Ink Detection panel): the same work was in the November submission S1.
- docs/32's two-model direction table: November S1. Field 5 says so.

## Checklist

- [x] Live form checked 2026-12-26: same five questions as November.
- [ ] User approves publishing docs/38, `runs/ink_side/` and this package; commit and push.
- [ ] All field-4 links return 200 after the push.
- [ ] User reads fields 4 and 5 once.
- [ ] User pastes the fenced answers, accepts the Terms, submits.
- [ ] Receipt compared with this file; mark it submitted.
