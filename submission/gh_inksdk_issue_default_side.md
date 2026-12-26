<!--
GitHub issue draft for LimeGS/ink-sdk (2026-12-26). POSTED at the user's request as LimeGS/ink-sdk#80
(2026-12-26T11:13:52Z, khj1222); checked via the API: title equal, body identical (2,741 chars, sha256 82d1b159).
  where: https://github.com/LimeGS/ink-sdk/issues/new  (no issue template; no CONTRIBUTING)
  title (paste into the title field):
    The default map can be the blind side: Studio on open-data volumes, the 9 µm readers on mesh renders
  paste: only the text below the --- line.
  before posting: re-read open issues/PRs and check that the profile defaults on main are still the same.

Facts behind the text (checked 2026-12-26; body 2,741 characters, sha256 82d1b159):
  - defaults: profile TOMLs, identical at b33bdba (what we ran, reports 0.1.2) and main 74a8217.
  - 50 receipts: primary_source "profile", forward and reverse both ALIVE (runs/c1_headroom, runs/dec_direction).
  - AUC ranges and sides: runs/ink_side/scores.json. orient: runs/ink_side/orient_meshes.json, run on main 74a8217.
  - no existing issue or PR on this found by search; #1 (pscamillo) is the prior work.

Korean (뜻): 기본으로 여는 지도의 방향이 프로필마다 고정인데, 우리 실행에서는 렌더 방식이 맞는 방향을 정했고 다섯 모델이 모두 같았다.
그래서 공개 표면 볼륨에선 Studio가, ink-sdk 메시 렌더에선 9 µm 리더 넷이 잉크가 안 보이는 지도를 먼저 보여 준다. 기본값을 바꾸는 건
답이 아니고(어느 쪽도 두 입력에 다 맞지 않음), 작은 변경 둘을 제안: (1) 콘솔에 "방향 미확인, 반대쪽 지도 파일은 이것" 한 줄,
(2) README에 위 두 줄 표와 Studio `reverse`의 적용 조건. 원하면 PR을 보내겠다. orient는 다섯 메시 렌더에서 답이 없었고(우리 부분 CT 탓일
수 있음), 기준만 낮추는 건 0500P2 s1 때문에 안전하지 않다. 시험 안 한 것과 Studio 점수가 held-out이 아님을 밝힘.
-->
---
The primary side is fixed per profile, but in my runs the side that shows ink depended on how the stack was rendered, and was the same for all five models I tried. So on either kind of input, one family opens on the blind map.

I ran Reader V3, Argus V3, Rectina m4, Reader V4 and `studio@softloss-20261023` on the five segments with open ink labels (PHerc0841 w00, ag144, ag174; PHerc0009B ag055; PHerc0500P2 s1), on main at b33bdba, leaving the side at its default. AUC against the labels:

| input | ink side | profiles whose default is the other side | their default map | their other map |
|---|---|---|---|---|
| open-data surface volume, pooled to about 9 µm | `forward`, 25/25 runs | Studio (`reverse`) | 0.49–0.65 | 0.87–0.96 |
| ink-sdk's render of the catalog mesh, no umbilicus | `reverse`, 25/25 runs | the four readers (`forward`) | 0.50–0.64 | 0.81–0.95 |

The two inputs have opposite layer order: ink-sdk renders without `--flip-normals`, and the open-data volumes match a render with it. All 100 maps passed the liveness gate, so nothing in the console output hints at the problem. #1 already showed for the ink_9um models that the side follows from the render; what I add is that Studio follows the same side.

[Before/after images on three scrolls, all scores and scripts](https://github.com/khj1222/vesuvius-challenge/blob/main/docs/38_ink_side_per_input.md)

I don't think changing the defaults helps, since neither side is right for both inputs. Two small changes would:

1. **Console:** when the primary came from the profile (`primary_source: "profile"`) and both maps exist, `infer` prints one line saying the side is unverified and naming the other map's file.
2. **README, "Scale and orientation":** the two rows above as a starting point, plus a note that Studio's `reverse` suits a `vc_render_tifxyz` render made without `--flip-normals`, not the open-data volumes.

I can send a PR for either or both. Would you take them?

On `orient`: it recommended nothing on the five mesh renders. Layer order was read correctly, but the CT correlation was 0.14–0.37, below the 0.5 threshold. I used local CT copies within ±24 voxels of the surface, so that may be my setup. Lowering the threshold alone would not be safe: on PHerc0500P2 s1 the outer-to-inner rule points to the blind side (median sagitta 56 voxels, so the sheet side counts as decided).

Not tested: renders with an umbilicus, meshes outside the catalog, and `studio@jeff-0846a-sub8`, which defaults to `forward`. Studio was trained on ag055 and on PHerc0841, so its AUCs are not held-out scores; I use them only to compare its two sides.

AI disclosure: run, checked and written with Claude (Anthropic, Opus 5.6) via Claude Code; I decided to report it.
