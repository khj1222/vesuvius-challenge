<!--
GitHub PR comment draft for LimeGS/ink-sdk#44 (2026-11-29). POSTED by the user as
https://github.com/LimeGS/ink-sdk/pull/44#issuecomment-7251668881 (2026-11-29T06:08:06Z, khj1222); checked via the API:
body identical (1,066 chars, sha256 of body + newline aa2e1841).
  where: https://github.com/LimeGS/ink-sdk/pull/44  (Conversation tab, comment box at the bottom)
  paste: only the text below the --- line. Re-read the PR first (11-29: open, 0 comments, 0 reviews).

Facts behind each sentence (planning/2026-11-29_inksdk_pr44/README.md, checked 2026-11-29):
  - tested head 81220d1 (PR head, on 62fa3b9), from a worktree on PYTHONPATH, not installed; import path checked.
  - Windows 11, Python 3.12, hasattr(os, "statvfs") False, our local AttributeError patch NOT used:
    `infer -p ink_9um@reader-v3` on PHerc0211 20261028201525-crop1711-lines123-v9, exit 0, ALIVE, 52 s.
    probability / _mean / _reverse .npy and preview.tif byte-identical (max |diff| 0) to the 11-27 map
    (0.1.1 + local patch), which was byte-identical to the 11-25 map from 0.1.0 → "byte-identical to 0.1.0's".
  - WSL, VC3D AppImage (sha256 c1e0ca2e...), `ink-sdk render` with fresh HOME (no cache), PHerc0841
    20260220213127-w00 mesh + local CT copy: canvas_rect {x 19, y 19, w 4721, h 4181} in RENDER_RECEIPT.json and
    .zattrs; = renderer stdout "auto-crop: [4721×4181 from (19,19)]" (11-14 log) and = our bridge's own
    recomputation (11-14). Render array identical to the 11-14 render (same cache key). Second run: cache hit,
    canvas_rect kept. Cache entry written by ink-sdk 2df3ab5 (11-14): cache hit, no canvas_rect key.
  - x != y: PR's _canvas_rect on the real 11-14 stdout of 20260220214732-ag144 → x 19, y 39, w 4681, h 4581;
    VC3D prints crop.x, crop.y (cv::Rect column, row). Not a fresh ag144 render (no CT copy for it).
  - not run: test suite (no pytest in our venvs); vc_render_tifxyz on Windows itself (we render in WSL).
  - our bridge = tools/ink_sdk_channel.py (public repo, 9285d99), recomputes the crop today; no change made yet.
  - segment names: PHerc0211 crop1711 = public, awarded. PHerc0841 20260220213127-w00 = public bucket, named in
    docs/29-30. "ag144" is OUR local folder name; public bucket name = 20260220214732-auto_grown_20260220144552896
    (checked in the bucket listing 11-29) -> the comment uses the public name.

Korean (뜻): 머지 전에 81220d1을 시험했다. (1) Windows에서 우리 로컬 패치 없이 0211 Reader V3가 돌고 결과가 0.1.0과
바이트 동일. (2) 실제 VC3D 렌더러(WSL)로 0841 w00을 캐시 없이 렌더하니 canvas_rect = (19,19, 4721×4181)로 렌더러
출력·우리가 따로 계산한 값과 같고, 캐시 재사용 때도 유지, PR 전 캐시는 필드가 없다(설명대로). x≠y인 ag144 실제 로그도
파서가 x 19, y 39로 읽음. 안 돌린 것: 테스트 모음, Windows에서 렌더러 직접 실행. 이걸로 우리 VC3D 채널 다리가 crop을
다시 계산하지 않고 읽을 수 있다. 고맙다.
---
Tested 81220d1 before merge:

- **#43, Windows 11 / Python 3.12, without my local patch:** `ink_9um@reader-v3` on PHerc0211 (`20261028201525-crop1711-lines123-v9`) runs, and the maps are byte-identical to 0.1.0's.
- **`canvas_rect`, real renderer** (VC3D AppImage in WSL, empty cache): PHerc0841 `20260220213127-w00` gives `{x: 19, y: 19, width: 4721, height: 4181}`, matching the renderer's `auto-crop: [4721×4181 from (19,19)]` and my own recomputation. A cache hit keeps it. An entry cached before this PR has no `canvas_rect`, as described. Because x = y there, I also ran `_canvas_rect` on a real log where they differ (`20260220214732-auto_grown_20260220144552896`, `from (19,39)`): x 19, y 39.

Not run: the test suite, and the renderer on Windows itself (I render in WSL).

With this, [`tools/ink_sdk_channel.py`](https://github.com/khj1222/vesuvius-challenge/blob/main/tools/ink_sdk_channel.py) can read the offset instead of recomputing it. Thanks!

AI disclosure: tested and written with Claude (Anthropic, Opus 5.5) via Claude Code; I decided to post it.
