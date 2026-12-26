#!/usr/bin/env bash
# The five models on ink-sdk's own renders of four more meshes (see PREDICTION_mesh_renders.md). Same build as run_volumes.sh.
# usage: run_mesh_renders.sh SEGMENT [...]   with SEGMENT one of ag144 ag174 s1 ag055
set -u
SDK=/e/envs/inksdk2/Scripts/ink-sdk.exe
R=E:/vesuvius-challenge/runs/dec_direction
VPY=E:/vesuvius-challenge/external/villa/ink-detection/.venv/Scripts/python.exe
declare -A UM=([ag144]=9.366 [ag174]=9.366 [s1]=9.362 [ag055]=8.64)
run(){ local s=$1 n=$2 p=$3; shift 3; local o=$R/mesh_$s/$n; [ -f "$o/INK_SDK_RECEIPT.json" ] && return; mkdir -p "$R/mesh_$s"; local t=$(date +%s)
 "$SDK" infer -p "$p" --surface-volume "$R/renders/$s/render" --pixel-um "${UM[$s]}" --models-dir E:/envs/inksdk_models --out "$o" --on-degenerate warn --overwrite "$@" > "$o.stdout.log" 2>&1
 echo "$s $n exit=$? $(( $(date +%s)-t ))s"; }
( for s in "$@"; do run $s studio studio@softloss-20261023; done ) &
( export PYTHONPATH=D:/vw23/vesuvius/src; for s in "$@"; do for m in reader-v3 argus-v3 rectina-m4 reader-v4; do run $s ${m//-/_} ink_9um@$m --villa D:/vw23 --python $VPY; done; done ) &
wait
