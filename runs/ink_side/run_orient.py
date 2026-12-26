"""ink-sdk's own geometric direction check on two stacks of PHerc0841 w00 (docs/38).
usage: run_orient.py INK_SDK_SRC MESH CT_ZARR OUT.json STACK_NAME=STACK_ZARR [...]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
from ink_sdk.orient import orient  # noqa: E402

out = {}
for arg in sys.argv[5:]:
    name, stack = arg.split("=", 1)
    r = orient(Path(sys.argv[2]), Path(stack), sys.argv[3], adapter="ink9um")
    s = r["stack"]
    out[name] = {"mesh_normal_points": r["sheet_side"]["normal_points"], "sheet_side_decided": bool(r["sheet_side"]["decided"]),
                 "slope_vx_per_layer": round(float(s["slope_vx_per_layer"]), 3),
                 "median_best_corr": round(float(s["median_best_corr"]), 3), "thresholds": s["thresholds"],
                 "stack_decided": bool(s["decided"]), "layer0_face": r["layer0_face"],
                 "recommended_primary": r["recommended_primary"], "reason": r["reason"]}
Path(sys.argv[4]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(out, indent=1))
