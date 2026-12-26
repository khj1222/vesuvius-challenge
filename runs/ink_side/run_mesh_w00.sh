#!/usr/bin/env bash
# Same ink-sdk build/models as run_volumes.sh, on the volume ink-sdk itself rendered from the w00 mesh.
set -u
SDK=/e/envs/inksdk2/Scripts/ink-sdk.exe
IN=E:/vesuvius-challenge/data/a_lite/PHerc0841_w00/_ink_sdk_real/render_mesh_pr44/render
OUT=E:/vesuvius-challenge/runs/dec_direction/mesh_w00
VPY=E:/vesuvius-challenge/external/villa/ink-detection/.venv/Scripts/python.exe
mkdir -p "$OUT"
run(){ local n=$1 p=$2; shift 2; [ -f "$OUT/$n/INK_SDK_RECEIPT.json" ] && return; local t=$(date +%s)
 "$SDK" infer -p "$p" --surface-volume "$IN" --pixel-um 9.366 --models-dir E:/envs/inksdk_models --out "$OUT/$n" --on-degenerate warn --overwrite "$@" > "$OUT/$n.stdout.log" 2>&1
 echo "$n exit=$? $(( $(date +%s)-t ))s"; }
( run studio studio@softloss-20261023 ) &
( export PYTHONPATH=D:/vw23/vesuvius/src; for m in v3:reader-v3 argus_v3:argus-v3 rectina_m4:rectina-m4 reader_v4:reader-v4; do run ${m%%:*} ink_9um@${m##*:} --villa D:/vw23 --python $VPY; done ) &
wait
