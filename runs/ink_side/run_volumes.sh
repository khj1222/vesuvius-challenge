#!/usr/bin/env bash
# C1 headroom table: ink-sdk profiles x openlabels9 segments (surface volumes, 21 layers).
set -u
SDK=/e/envs/inksdk2/Scripts/ink-sdk.exe
SVD=E:/vesuvius-challenge/data/ink_9um/surface-volumes/openlabels9
OUT=E:/vesuvius-challenge/runs/c1_headroom
M=E:/envs/inksdk_models
VILLA=D:/vw23
VPY=E:/vesuvius-challenge/external/villa/ink-detection/.venv/Scripts/python.exe
LOG=$OUT/run.log
mkdir -p "$OUT"
declare -A UM=([pherc0841-w00]=9.612 [pherc0841-ag144]=9.612 [pherc0841-ag174]=9.612 [pherc0009b-ag055]=9.604 [pherc0500p2-s1]=8.86)
run() {  # seg name profile [extra]
  local seg=$1 name=$2 prof=$3; shift 3
  local o="$OUT/$seg/$name"
  if [ -f "$o/INK_SDK_RECEIPT.json" ]; then echo "skip $seg $name" >> "$LOG"; return; fi
  local t0=$(date +%s)
  echo "start $seg $name $(date -Is)" >> "$LOG"
  "$SDK" infer -p "$prof" --surface-volume "$SVD/$seg.zarr" --pixel-um "${UM[$seg]}" --models-dir "$M" --out "$o" \
      --on-degenerate warn --overwrite "$@" > "$o.stdout.log" 2>&1
  echo "end $seg $name exit=$? $(( $(date +%s) - t0 ))s" >> "$LOG"
}
SEGS=${SEGS:-"pherc0841-w00 pherc0841-ag144 pherc0841-ag174 pherc0009b-ag055 pherc0500p2-s1"}
PROFS=${PROFS:-"reader_v3 argus_v3 rectina_m4 reader_v4 studio"}
for seg in $SEGS; do mkdir -p "$OUT/$seg"; for p in $PROFS; do
  case $p in
    reader_v3)  PYTHONPATH=D:/vw23/vesuvius/src run $seg $p ink_9um@reader-v3 --villa $VILLA --python $VPY ;;
    argus_v3)   PYTHONPATH=D:/vw23/vesuvius/src run $seg $p ink_9um@argus-v3 --villa $VILLA --python $VPY ;;
    rectina_m4) PYTHONPATH=D:/vw23/vesuvius/src run $seg $p ink_9um@rectina-m4 --villa $VILLA --python $VPY ;;
    reader_v4)  PYTHONPATH=D:/vw23/vesuvius/src run $seg $p ink_9um@reader-v4 --villa $VILLA --python $VPY ;;
    studio)     run $seg $p studio@softloss-20261023 ;;
  esac
done; done
echo "all done $(date -Is)" >> "$LOG"
