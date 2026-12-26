#!/usr/bin/env bash
# Fetch the CT within 24 voxels of each mesh, then render it with ink-sdk (render_mesh_wsl.sh, inside WSL). About 15 GB of CT.
set -u
W=E:/vesuvius-challenge; H=$W/runs/ink_side; L=$W/runs/dec_direction/logs; OUT=$W/runs/dec_direction/renders; mkdir -p "$OUT" "$L"
one(){ local n=$1 vol=$2 mesh=$3 ct=$4 t=$(date +%s)
 python "$H/fetch_ct_band.py" "$vol" "$mesh" "$ct" > "$L/$n.fetch.log" 2>&1; echo "$n fetch exit=$? $(( $(date +%s)-t ))s $(tail -1 "$L/$n.fetch.log")"; t=$(date +%s)
 w(){ echo "/mnt/e/${1#E:/}"; }
 MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash "$(w $H/render_mesh_wsl.sh)" "$(w $mesh)" "$(w $ct)" "$(w $OUT/$n)" > "$L/$n.render.log" 2>&1; echo "$n render exit=$? $(( $(date +%s)-t ))s"; }
A=$W/data/a_lite; C=$W/data/ct_partial; V=PHerc0841/volumes/20250821151531-9.366um-1.2m-113keV-masked.zarr
( one ag144 $V $A/PHerc0841_ag144/20260220214732-ag144 $C/PHerc0841_ag144ag174band.zarr; one ag174 $V $A/PHerc0841_ag174/20260221022814-ag174 $C/PHerc0841_ag144ag174band.zarr ) &
( one s1 PHerc0500P2/volumes/20250820143440-9.362um-1.2m-113keV-masked.zarr $A/PHerc0500P2_s1/mesh $C/PHerc0500P2_s1band.zarr; one ag055 PHerc0009B/volumes/20250521125136-8.640um-1.2m-116keV-masked.zarr $A/PHerc0009B_ag055/mesh $C/PHerc0009B_ag055band.zarr ) &
wait; echo ALLDONE
