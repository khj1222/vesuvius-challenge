<!--
GitHub issue comment draft for LimeGS/ink-sdk#17 (2026-12-10). NOT POSTED.
  where: https://github.com/LimeGS/ink-sdk/issues/17  (closed 2026-12-10 03:44Z when #45 merged; comments still allowed)
  paste: only the text below the --- line. Re-read #17 and #45 first (12-10: last #17 comment = LimeGS 11-27).

Facts behind each sentence (private planning/2026-12-05_training_overlap/README.md, re-checked 2026-12-10):
  - ink-sdk main e1721f7 (#45 merge). Builtin registry: ink_9um s42/s43, dense-native, v8-in, TRACE v3B, A-hn.
    jo-tud's table (#17, 11-14): Reader v2/v3, Rectina m4, TRACE, A-hn, hecate, canonical, TimeSformer x3.
    Not covered anywhere: argus-v2, argus-v3, reader-v4, studio softloss, jeff x3.
  - weights read = profile sha256: argus-v2 659130f7, argus-v3 2d887d2b, reader-v3 ea405417,
    jeff readerv3_001000.pth 7b78270e (torch.load weights_only=True; results/configs.json).
  - Argus embedded config = Reader V3's (cmp.py): same datasets, same checkpoint
    <ROOT>/data/v2ctx_v2_256_long256/train/ckpt_030000.pth, num_iterations 20000; cards: 12 000 iterations,
    lr 2.5e-4 (V2). 
  - ink-swarm 0adb666f native_v2_prep.py:100 `... or blocks[:1]`, :18 VAL = the three ids; train.py:79
    `train_mask = sup & ~val`. reader-v2-labels 112fe71e manifest = 70 = Reader V3 embedded native v2 rows exactly.
    V3 run 4: transfer_prep.py + prep.py fetch default (all team cases); the fetched subset is not published.
  - Argus cards: "Never used for training or selection: PHerc0841 and PHerc1447." Reader V3 start not pinned.
    #45 dense-native precedent: unidentified start -> no held-out record.
  - reader-v4 card (cards/reader-v4.md): from scratch; labels "Built from Reader V3's training corpus";
    0306B "never-seen scroll", 0139 w047 "held-out line". reader-v4.pth config NOT read.
  - Studio bf66f753: README "PHerc0211 is excluded from training"; CPT README "No PHerc0211 pixel is used for
    training" + "the final checkpoint was not selected on these labels"; Expanded9 card "No PHerc0211 data or labels
    were used for training, fine-tuning, or validation". eval segments = 9 author-local names, none in the open-data
    bucket (PHerc0211/segments/ has only 20261028201525-crop1711-lines123-v9). Soft-loss README reports PHerc0211 AP
    at each stage (0.8222 -> 0.8226) and concludes "without losing PHerc0211 ranking".
    mixture.json 116 rows -> 109 with a public id -> 97 distinct (0139 26, Paris4 25, 0500P2 18, 0172 17, 1667 6,
    0343P 5) (results/studio_multiscroll_rows_116.csv). Scratch stage = random init on 814/841/9B donor-spiral data.
  - jeff readerv3_001000.pth config: step 999, out_dir runs/mix28x_ps7_s1, checkpoint runs/mix28_ps6_s1/ckpt_002000,
    val_every 1e9, datasets[4] = 0841 20260221022814 + 20260220213127 (labels mix25/labels),
    fixed_scroll_prior 0841: 1 per batch. Also 1447 20260930144760, 0306B 20261104000001, 0343 20261007000000,
    0139 20260108000000 (= w041 in #45's table), 0009B x4, 0172 x1 (20251112000002 = w087), 0500P2 x2
    (20250825181859, 20250825181917), 0846A x16 + 0846Ax x121. 12-10 Fable review caught the earlier '0172 x2,
    no 0500P2' error (also in the private README Finding 2, fixed there). 1447 20260930144760, 0306B 20261104000001,
    0343 20261007000000 are NOT in the open-data bucket (checked 12-10); 0172/0500P2/0841/0139/0009B ids are.
    Batch prior sums to 14 (0841: 1 sample from 2 segments).
  - Reader V3 embedded description: 'Reader V3: Reader v2 continued on 256 px tiles (30k it), then on 384 px tiles
    (20k it, this config)'. jo-tud table: Reader v2 and v3 x 0841 = Hs.
  - Studio CPT README: evaluation 'every 2,000 updates: PHerc0211 held-out AP'; run notes: step-2,000 dip
    (PHerc0211 0.795) -> peak LR 6e-5 + EMA from update 2,167. Goal line 'close the gap ... on PHerc0211'.
    Soft-loss evaluates every 1,000 updates. Profile pins Studio 235e3be8; quotes present at 235e3be8 and bf66f753.
  - A-hn profiles also carry upstream = v8-in (field = code family), so no 'profile error' claim.
  - ink-sdk README (main e1721f7) line 14, caption of the first figure: "One real run on public data none of the
    9 µm models was trained on (PHerc0841 w00, Reader V3; ...". After the 12-10 Fable review: body 5,109 chars, sha256(body+\n) 1980c0e7.
  - v8in jeff profile: upstream = YoussefMoNader/ink-8um-v8in; card table: fine-tuned from Prodigle/pherc0306b-ink-ahn.
  - Big-prize rule: nothing here is a reading or a discovery; training lists of public checkpoints only.

Korean (뜻): #45가 머지됐으니, #45에도 jo-tud 표에도 없는 프로필 7개(Argus V2·V3, Reader V4, Studio soft-loss, jeff 셋)의
학습 출처를 정리해 둔다. (1) Argus .pth 안의 config는 Reader V3 것을 물려받은 것이라 Argus 목록으로 읽으면 안 된다.
Argus 자기 데이터는 ink-swarm 코드상 reader-v2-labels 70개 중 67개 학습, 3개는 선택용인데, 70개 전부 이미 Reader V3
목록에 있어 겹침은 대부분 상속 → Argus 항목 전에 Reader V3 항목이 필요하다. 0841·1447 held-out은 카드에 있지만 Reader V3
시작 가중치가 공개 고정되지 않아 #45 규칙상 unknown. (2) Reader V4는 처음부터 학습, Reader V3 말뭉치로 라벨 → 그 목록이
in-sample, 0306B·0139 w047은 명시된 held-out(가중치 안의 config는 안 읽음). (3) Studio: 공개 세그먼트 97개 in-sample,
0211은 세 문서가 학습 제외를 명시하니 두루마리 전체로 held-out(평가 세그먼트 9개는 공개 id가 없음), 단 soft-loss 단계는
0211 점수를 보며 판단했다는 단서. 0841은 donor 데이터로 학습해 unknown. (4) jeff Reader V3는 0841 w00을 매 배치 학습함 →
이 프로필에선 0841 w00이 in-sample(SDK README 예시 세그먼트). jeff studio·v8in은 목록 없음, v8in 프로필의 upstream은
v8-in인데 카드는 A-hn에서 미세조정했다고 함. 원하면 #45 형식의 후속 PR로 만들겠다(마지막 문장, 빼도 됨).
---
Now that #45 is merged, here are training sources for the seven profiles that neither #45 nor jo-tud's table above covers. Read at ink-sdk `e1721f7`; every weights file I opened matches its profile's sha256.

**Argus V2 / V3** ([`ruiconte/argus-v2`](https://huggingface.co/ruiconte/argus-v2), [`ruiconte/argus-v3`](https://huggingface.co/ruiconte/argus-v3))
- The config embedded in `argus-v2.pth` and `argus-v3.pth` equals Reader V3's except `description` and `patch_size`: same `datasets`, same start `checkpoint` (`.../v2ctx_v2_256_long256/train/ckpt_030000.pth`), 20,000 iterations, where the cards say 12,000. It was carried over from the start weights, so it is not Argus's training list.
- Argus's own data, from the cards and [`ruiconte/ink-swarm`](https://github.com/ruiconte/ink-swarm) at `0adb666f`: the 70 native segments of `domenicor046/reader-v2-labels` (`112fe71e`). `native_v2_prep.py` keeps at least one block per segment (`or blocks[:1]`), so 67 are trained on. The three `VAL` segments are only used for checkpoint selection (`train_mask = sup & ~val`): 0139 `20260302000001` (w050), 0009B `20250511200236`, 0814 `20250925212701`. V3's run 4 adds 2.4 µm team label cases (the card names 0139, 1667, Paris 4 and 0814); which cases were fetched is not published.
- All 70 are in Reader V3's embedded list (exact match), so Argus's overlap is mostly inherited. An Argus entry needs a Reader V3 entry first.
- Both cards say PHerc0841 and PHerc1447 were never used for training or selection. Reader V3's own description says it is "Reader v2 continued", and jo-tud marked Reader v2 and v3 × 0841 as held out (stated). The intermediate checkpoint and its list are not published, so whether the card statements are enough is your call; if not, Argus × 0841 stays unknown. 1447 is unknown either way (Reader v3 is `?` there).

**Reader V4** ([`domenicor046/reader-v4`](https://huggingface.co/domenicor046/reader-v4)): the card says trained from scratch, with labels "Built from Reader V3's training corpus". So in-sample = Reader V3's list. Held out, stated: PHerc0306B (scroll) and 0139 w047. I did not read the config inside `reader-v4.pth`.

**Studio soft-loss** ([`priyankaranke/vesuvius-studio-multiscroll-cpt`](https://github.com/priyankaranke/vesuvius-studio-multiscroll-cpt); the quotes below are at both the profile's pin `235e3be8` and `bf66f753`)
- Lineage: scratch (random init) on 0814/0841/0009B donor-spiral data → multi-scroll CPT → soft-loss (same data). `mixture.json` has 116 rows. 109 of them carry a public segment id, which gives 97 distinct segments (0139 26, Paris4 25, 0500P2 18, 0172 17, 1667 6, 0343P 5).
- PHerc0211, whole scroll: the README ("PHerc0211 is excluded from training"), the CPT README (no PHerc0211 pixel used; final checkpoint not selected on those labels) and the Expanded9 card all say no PHerc0211 data was trained on. Its nine evaluation segments are not public, so a scroll-level spec (`segment_id: "*"`) is the only form a user's input can match. But PHerc0211 AP was watched during training: the CPT stage evaluated it every 2,000 updates and lowered the peak LR (and added an EMA) after the step-2,000 dip, and the soft-loss stage checked it every 1,000 updates. Whether that counts as held out (stated) or as selection-like (unknown) is your call.
- PHerc0841 stays unknown, not held out: the donor-spiral data has no public segment keys.

**jeff 0846A Submission 8** ([`pscamillo/jeff-0846a-submission-8`](https://huggingface.co/pscamillo/jeff-0846a-submission-8) at `7fe23e69`)
- `ink_9um@jeff-0846a-sub8`: the config inside `readerv3_001000.pth` is the run's own (out_dir `mix28x_ps7_s1`, step 999, no validation). Its training datasets include **PHerc0841 `20260220213127` (w00)** and `20260221022814`, with one 0841 sample in every batch of 14. So 0841 w00 is in-sample for this profile. (The README's first figure calls it "public data none of the 9 µm models was trained on"; that caption predates this profile and is about Reader V3.) The list also has 0139 `20260108000000` (w041), 0009B ×4, 0500P2 `20250825181859` and `20250825181917`, 0172 `20251112000002` (w087) and 0846A, plus one surface each from 1447, 0306B and 0343 under run-local ids that are not in the open-data bucket (scroll-level only). Per the card it also inherits Reader V3's list. Its start run (`mix28_ps6_s1`) is not published, so held out can only be unknown.
- `studio@…` and `v8in@…`: no training list published. The card says the v8in file was fine-tuned from `Prodigle/pherc0306b-ink-ahn`, so `fine_tuned_from` should be A-hn (which adds 1447 w058/w060 through its anchors).

Not checked: Reader V3's intermediate checkpoint, the config inside `reader-v4.pth`, which team cases Argus V3 run 4 fetched, and any overlap beyond segment keys.

If it helps, I can turn this into a follow-up PR in #45's format (Reader V3 first, then Argus), with tests, or leave it for #45's planned per-lineage follow-ups.

AI disclosure: read and written with Claude (Anthropic, Opus 5.5) via Claude Code, fact-checked by a second Claude model (Fable 5.2); I decided to post it.
