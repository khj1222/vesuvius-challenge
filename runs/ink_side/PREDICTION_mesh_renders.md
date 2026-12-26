# Which side will show ink on four more mesh renders? Written before rendering

Written 2026-12-26T19:25:54+09:00, before any of these four meshes was rendered without `--flip-normals` and before any
model was run on such a render. Not posted anywhere in advance; the sha256 is recorded in our log.

**Already known.** (a) PHerc0841 w00: normals point inward, the unflipped render shows ink in `reverse`, 5 of 5 models.
(b) On the open-data surface volumes of all five segments ink is in `forward`. (c) We hold older `--flip-normals`
renders of ag144 and ag174 with Reader V3 maps, where `forward` is the ink side, so those two are close to a
formality. The real test is PHerc0500P2 s1.

**Rule.** ink-sdk's `orient` calibration (pscamillo): the `ink9um` map that sees ink is the one whose stack runs from the
outer to the inner face. An unflipped `vc_render_tifxyz` stack runs against the mesh normal (measured on w00, slope -1).
So inward normals give `reverse`, outward normals give `forward`. We assume the same rule for Studio.

| segment | mesh | normals (ink-sdk `sheet_side`, median sagitta in voxels, threshold 20) | predicted ink side | default that would be blind |
|---|---|---|---|---|
| PHerc0841 ag144 | 9.366 um | inward (+184) | reverse | Reader V3, Argus V3, Rectina m4, Reader V4 |
| PHerc0841 ag174 | 9.366 um | inward (+194) | reverse | the same four |
| PHerc0500P2 s1 | 20250825181859-on-20250820143440-9.362um | outward (-56) | forward | Studio |
| PHerc0009B ag055 | 20250919125754-on-20250521125136-8.64um | undecided (-14) | no prediction | none |

**Method.** `ink-sdk render` (main b33bdba) with no umbilicus and default `--normal auto`, from a local copy of the CT
within 24 voxels of the surface; then the five models of docs/38 with `--on-degenerate warn`, both directions.
Labels are placed by nearest neighbour on the full render canvas and cut at the receipt's `canvas_rect`.

**Placement check, without labels or models.** The middle layer must correlate best at a shift of at most 2 px with an
independent render of the same canvas (the team's native 9 um surface volume for 0009B and 0500P2; our earlier
`--flip-normals` render for ag144 and ag174). If it fails, the segment is reported as failed, not scored.

**Decision.** The ink side of a run is the direction with the higher AUC in the supervision mask. A prediction is
confirmed if all five models have it on the predicted side, refuted if all five have the other side, and mixed otherwise. All
four segments are reported whatever comes out. No second attempt with other meshes or settings.
