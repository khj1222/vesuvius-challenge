"""Label-free placement check of ink-sdk's mesh renders (PREDICTION_mesh_renders.md).

usage: check_mesh_placement.py RENDER_DIR REFERENCE_ZARR_LEVEL0 [OUT.json]
RENDER_DIR has 0/ and RENDER_RECEIPT.json; the reference is an independent render of the uncropped canvas (path or URL).
In nine 768 px windows, layers of the render are matched to the reference layers at shifts of up to 8 px."""
import json
import sys
from pathlib import Path

import numpy as np
import zarr
from scipy.ndimage import gaussian_filter

render, reference = Path(sys.argv[1]), sys.argv[2]
rect = json.loads((render / "RENDER_RECEIPT.json").read_text(encoding="utf-8"))["canvas_rect"]
a, b = zarr.open_array(str(render / "0"), mode="r"), zarr.open_array(reference, mode="r")
W, S = 768, 8
hp = lambda x: x - gaussian_filter(x, 12)  # paper texture, not the slow brightness of the sheet


def ncc_shift(p, q):
    best = (-2.0, 0, 0)
    p = p[S:-S, S:-S] - p[S:-S, S:-S].mean()
    for dy in range(-S, S + 1):
        for dx in range(-S, S + 1):
            r = q[S + dy:q.shape[0] - S + dy, S + dx:q.shape[1] - S + dx]
            r = r - r.mean()
            best = max(best, (float((p * r).sum() / np.sqrt((p * p).sum() * (r * r).sum() + 1e-9)), dy, dx))
    return best


rows, nz = [], a.shape[0]
for fy in (0.3, 0.5, 0.7):
    for fx in (0.3, 0.5, 0.7):
        y, x = int(a.shape[1] * fy) - W // 2, int(a.shape[2] * fx) - W // 2
        A = np.asarray(a[:, y:y + W, x:x + W]).astype(np.float32)
        if (A[nz // 2] == 0).mean() > 0.2:
            continue
        Y, X = y + rect["y"], x + rect["x"]
        B = [hp(l) for l in np.asarray(b[:, Y:Y + W, X:X + W]).astype(np.float32)]
        row = {"y": Y, "x": X, "layers": {}}
        for k in (nz // 2 - 4, nz // 2, nz // 2 + 4):
            p = hp(A[k])
            zero = [float(np.corrcoef(p.ravel(), q.ravel())[0, 1]) for q in B]  # layer by zero-shift match, then the shift
            j = int(np.argmax(zero)) if max(zero) > 0.3 else max(range(len(B)), key=lambda i: ncc_shift(p, B[i])[0])
            c, dy, dx = ncc_shift(p, B[j])
            row["layers"][k] = {"reference_layer": j, "corr": round(c, 3), "dy": dy, "dx": dx}
        rows.append(row)
mid = [r["layers"][nz // 2] for r in rows]
slope = [(r["layers"][nz // 2 + 4]["reference_layer"] - r["layers"][nz // 2 - 4]["reference_layer"]) / 8 for r in rows]
out = {"canvas_rect": rect, "render_shape": list(a.shape), "reference": str(reference).split("vesuvius-challenge/")[-1],
       "reference_shape": list(b.shape), "windows": len(rows), "median_corr": float(np.median([m["corr"] for m in mid])),
       "median_shift_yx": [float(np.median([m[d] for m in mid])) for d in ("dy", "dx")],
       "max_abs_shift": max(max(abs(m["dy"]), abs(m["dx"])) for m in mid), "reference_layers_per_render_layer": float(np.median(slope))}
out["placement_ok"] = max(map(abs, out["median_shift_yx"])) <= 2
print(json.dumps(out))
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps({**out, "detail": rows}, indent=1) + "\n", encoding="utf-8", newline="\n")
