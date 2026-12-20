<!--
GitHub PR comment for LimeGS/ink-sdk#72 (2026-12-20). POSTED by the user 2026-12-20T10:34:46Z, issuecomment-7885096141; posted body == this draft (3,627 chars, sha256(body + newline) 2c0b723f). Replaces the unposted #17 draft
(submission/gh_inksdk_issue17_overlap_comment.md): #72 (dlescanogithub, head c721e6a, 0 comments on 12-20) now carries
most of that table from the model cards, so only what the cards do not say is kept here.
  where: https://github.com/LimeGS/ink-sdk/pull/72  (Conversation tab comment, not a line review)
  paste: only the text below the --- line. Re-read #72 first (new commits / comments since c721e6a?) and #73.

What #72 already has (dropped from the #17 draft): Argus V2 selection = 0139 w050, 0009B 20250511200236, 0814
20250925212701; Argus/Rectina 0841+1447 stated; jeff v8in fine_tuned_from a-hn; Reader V4 from scratch on Reader V3's
corpus; Studio 0211 stated held out (scroll level); Reader V3 = no list, unidentified start.

Facts behind each sentence (private planning/2026-12-05_training_overlap/README.md Findings 1-5 + 12-10 section;
re-counted 2026-12-20 from results/configs.json with jefflist.py and planning/2026-12-20_inksdk_pr72/peek_configs.py):
  - profile pins on ink-sdk main (b33bdba = 6d0f6bb minus .mailmap): argus-v2 659130f7, argus-v3 2d887d2b, reader-v3
    ea405417, jeff readerv3_001000.pth 7b78270e = the files read (torch.load weights_only=True).
  - reader-v3.pth config.datasets: 13 groups, 99 segments: aligned team cases pherc0139-w016/w035/w039/... 6 + pseudo 3
    (w017/w028/w029), pherc1667 4 + pseudo 2, phercparis4 8, pseudo pherc0814-46527; native9 0139 w035/w039/w040/w041/w044;
    v2: 0009B 14, 0139 20, 0814 8, 0500P2 18, 0343P 6, 0172 4 = 70 = reader-v2-labels 112fe71e manifest exactly.
    start checkpoint <ROOT>/data/v2ctx_v2_256_long256/train/ckpt_030000.pth. Case numbers != public w (see #45 _P0139).
  - #72 test line: lookup_profile("ink_9um@argus-v2", "PHerc0139", "w050")["status"] is None  # selection only.
    training_overlap.py: in_sample of any lineage entry counts (seen_by "base model", inherited True).
  - Argus embedded config = Reader V3's except description/patch_size; 20,000 iterations vs card 12,000.
  - ink-swarm 0adb666f (and Argus V2 commit be2c6b8c9): native_v2_prep.py `or blocks[:1]`; VAL = the three ids;
    train.py train_mask = sup & ~val; same VAL for every run (V3 = four runs + run 4 adds 2.4 um team renders).
  - jeff readerv3_001000.pth config: 10 groups (segments_path /vesuvius/reader-v3/data/mix25/labels):
    0846A 16 (20260927134931 ...), 0343 20261007000000, 0009B 4 (20250919125754, 20250919132115, 20250919130642,
    20250510172639), 1447 20260930144760, 0841 20260221022814 + 20260220213127 (= w00), 0172 20251112000002 (w087),
    0139 20260108000000 (w041), 0500P2 20250825181859 + 20250825181917, 0306B 20261104000001, 0846Ax 121.
    fixed_scroll_prior sums to 14 with 0841: 1. checkpoint runs/mix28_ps6_s1/ckpt_002000, out_dir mix28x_ps7_s1, step 999.
    1447/0306B/0343 ids not in the open-data bucket (checked 12-10).
  - ink-sdk README line 14 (main 6d0f6bb): "*One real run on public data none of the 9 µm models was trained on
    (PHerc0841 w00, Reader V3; ..." — unchanged by #72.
  - Studio (pins 235e3be8 / bf66f753): CPT README evaluates "every 2,000 updates: PHerc0211 held-out AP"; run notes
    step-2,000 dip (0.795) -> peak LR 6e-5 + EMA from update 2,167; soft-loss evaluates every 1,000 updates and says
    "without losing PHerc0211 ranking". mixture.json 116 rows -> 109 public ids -> 97 distinct
    (results/studio_multiscroll_rows_116.csv).
  - CSVs offered: results/argus_reader_v2_labels_70.csv, results/studio_multiscroll_rows_116.csv; a Reader V3 99-row
    list would be written from configs.json before posting it.
  - Big-prize rule: training lists of public checkpoints only; no reading, no discovery.

Korean (뜻): #72가 카드 기준으로 대부분을 넣었으니, 카드에 없고 가중치 파일 안에만 있는 사실 넷을 보탠다.
(1) Reader V3: 카드엔 목록이 없지만 reader-v3.pth 안의 config에 99개 세그먼트(팀 라벨 케이스 + native9 0139 다섯 +
reader-v2-labels 70개와 정확히 같은 목록)가 있다. #45가 dense-native에 쓴 것과 같은 종류의 출처. 시작 가중치는 공개 핀이
아니라 held-out은 지금처럼 unknown. 이걸 넣으면 Argus의 선택 세그먼트 셋이 Reader V3에서 이미 학습된 것이라 #72 테스트의
"argus-v2 × 0139 w050 = selection only"가 in-sample로 바뀐다. (2) Argus: ink-swarm 코드상 세그먼트마다 블록이 최소 하나라
VAL 셋을 뺀 67개가 세그먼트 단위 in-sample이고, VAL은 모든 실행에서 같아 Argus V3에도 선택 셋이 있다(#72는 V2에만).
Argus .pth 안의 config는 Reader V3 것을 물려받은 것이라 Argus 목록으로 읽으면 안 된다. (3) jeff reader: 가중치 안 config에
나머지 두루마리가 다 있고, 그중 0841 w00(README 첫 그림의 예시 세그먼트)이 매 배치 학습됨 → 이 프로필에선 in-sample,
1447도 학습(공개 id 아님)이라 ink3d-check와 관련. README 첫 그림 문구는 Reader V3에는 맞지만 모든 9 µm 프로필엔 이제 아님.
(4) Studio 0211: 학습 중 0211 점수를 보고 학습률을 바꿨으니 held-out인지 선택에 가까운지는 관리자 판단. 공개 세그먼트
97개 목록도 있음. 마지막: CSV를 여기 올리거나 이 브랜치 위에 PR로 만들 수 있다.
---
Thanks for this. It covers most of what I had drafted for #17 from the cards. Here are four things that only the checkpoints themselves say. I read them at ink-sdk `6d0f6bb`, and each weights file matches its profile's sha256.

**1. Reader V3 has a training list, inside the weights.** The card names none, but the config embedded in `reader-v3.pth` (`ea405417`) lists 13 dataset groups with 99 segments:
- the team's aligned label cases: 0139 6 + 3 pseudo, 1667 4 + 2 pseudo, Paris4 8, 0814 `46527` pseudo (these are case numbers, so they map through a table like #45's `_P0139`);
- native 9 µm 0139 w035, w039, w040, w041, w044;
- 70 native segments that equal the `domenicor046/reader-v2-labels` manifest (`112fe71e`) exactly.

That is the same kind of source #45 uses for dense-native. Its start checkpoint (`.../v2ctx_v2_256_long256/train/ckpt_030000.pth`) has no public pin, so held out stays unknown, as you have it. One effect: Argus's three selection segments are in this list, so `argus-v2 × 0139 w050` would become in-sample through the base instead of "selection only" (the assertion in `test_new_registry_entries_keep_segment_flags_honest`).

**2. Argus's segments can be listed.** In [`ruiconte/ink-swarm`](https://github.com/ruiconte/ink-swarm) at `0adb666f`, `native_v2_prep.py` takes a random block share but keeps at least one block per segment (`or blocks[:1]`). So the 67 non-`VAL` segments of the 70 are each in-sample. `VAL` is the same in every run, so Argus V3 has the same three selection segments; #72 records them for V2 only. Also, the config embedded in `argus-v2.pth` and `argus-v3.pth` is Reader V3's (same datasets and start checkpoint, 20,000 iterations where the cards say 12,000). It came with the start weights, so it is not Argus's own list.

**3. jeff's reader names its other scrolls inside the weights.** The config in `readerv3_001000.pth` (`7b78270e`) has 10 dataset groups:
- **PHerc0841 `20260220213127` (w00) and `20260221022814`**, with one 0841 sample in every batch of 14;
- 0139 `20260108000000` (w041), 0009B ×4, 0500P2 `20250825181859` and `20250825181917`, 0172 `20251112000002` (w087);
- 0846A 16 + 121;
- one surface each from PHerc1447 (`20260930144760`), 0306B (`20261104000001`) and 0343 (`20261007000000`), under ids that are not in the open-data bucket, so scroll level only.

Its `checkpoint` is a jeff run (`mix28_ps6_s1/ckpt_002000`), not the public Reader V3 file. So for `ink_9um@jeff-0846a-sub8`, 0841 w00 is in-sample, and PHerc1447 was trained on, which matters for `ink3d-check`. The caption of the README's first figure ("public data none of the 9 µm models was trained on (PHerc0841 w00, Reader V3 …)") still holds for Reader V3, but no longer for every 9 µm profile.

**4. Studio and PHerc0211.** #72 records PHerc0211 as stated held out for both stages, which matches the READMEs. One caveat: the CPT stage evaluated PHerc0211 AP every 2,000 updates and lowered the peak LR (adding an EMA) after the step-2,000 dip, and the soft-loss stage checked it every 1,000 updates ("without losing PHerc0211 ranking"). Whether that still counts as held out or is closer to selection is your call. Separately, `mixture.json` maps to 97 distinct public segments (0139 26, Paris4 25, 0500P2 18, 0172 17, 1667 6, 0343P 5), if you want segment-level `in_sample` rather than the partial scroll list.

I have the id lists as CSV (Reader V3's 99, Argus's 70 with their use, Studio's rows). I can post them here or open a PR on top of this branch, whichever is easier.

AI disclosure: read and written with Claude (Anthropic, Opus 5.5) via Claude Code; I decided to post it.
