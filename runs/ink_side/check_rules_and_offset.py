"""Two follow-up checks for docs/38 (2026-12-28). Run from the repository root; needs the local maps and labels.

  python runs/ink_side/check_rules_and_offset.py    -> runs/ink_side/rules_and_offset.json

1. Label-free rules: does the map with the larger separation (mean of pixels > 0.5 minus mean of the rest, villa #1867 /
   #1946) or the larger standard deviation show the ink? "valid" = pixels where either direction is non-zero.
2. Mesh renders: AUC of both directions after moving the labels by the offset of docs/33 (g = 7.4 px on both axes, tried
   as 4..10 px towards the origin and away from it), to see whether the label offset could change the ink side.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import ink_side_check as isc  # noqa: E402

W058 = ROOT / "data/pherc1447/w058/_ink_sdk"
SHIFTS = [0, 4, 7, 10, -4, -7, -10]


def load(folder):
    return [np.asarray(np.load(folder / n, mmap_mode="r"), np.float32) for n in ("probability.npy", "probability_reverse.npy")]


def separation(p):
    hi = p > 0.5
    return float(p[hi].mean(dtype="f8") - p[~hi].mean(dtype="f8")) if 0 < hi.sum() < hi.size else float("nan")


def auc(p, y):
    q = np.round(np.clip(p, 0, 1) * 65535).astype(np.int64)
    pos, neg = (np.bincount(q[m], minlength=65536).astype("f8") for m in (y, ~y))
    return float((pos * (np.cumsum(neg) - neg / 2)).sum() / (pos.sum() * neg.sum()))


def job(args):
    group, name, folder, ink = args
    f, r = load(Path(folder))
    valid = (f > 0) | (r > 0)
    out = {"ink_side": ink}
    for key, v in (("valid", valid), ("all_pixels", np.ones_like(valid))):
        s = [separation(f[v]), separation(r[v])]
        d = [float(m[v].std(dtype="f8")) for m in (f, r)]
        out[key] = {"separation": [round(x, 4) for x in s], "std": [round(x, 4) for x in d],
                    "separation_right": ("forward" if s[0] > s[1] else "reverse") == ink,
                    "std_right": ("forward" if d[0] > d[1] else "reverse") == ink}
    if group == "mesh":
        inkl, sup = isc.labels(name.split("/")[0])
        out["auc_forward_reverse_by_label_shift_px"] = {}
        for s in SHIFTS:
            a, b = (np.roll(m, (s, s), (0, 1)) for m in (inkl, sup))
            b = b.copy()
            b[: max(s, 0)] = b[:, : max(s, 0)] = False
            if s < 0:
                b[s:] = b[:, s:] = False
            out["auc_forward_reverse_by_label_shift_px"][str(s)] = [round(auc(m[b], a[b]), 4) for m in (f, r)]
    return group, name, out


if __name__ == "__main__":
    w058 = [m for m in json.loads((ROOT / "runs/ink_side/pherc1447_w058.json").read_text(encoding="utf-8"))["runs"]]
    jobs = [("w058", m, str(W058 / m), "forward") for m in w058]
    jobs += [("volume", f"{s}/{m}", str(isc.run_dir(s, m)), "forward") for s in isc.SEGMENTS for m in isc.MODELS]
    jobs += [("mesh", f"{s}/{m}", str(isc.run_dir(s, m)), "reverse") for s in isc.MESHES for m in isc.MODELS]
    res = {"w058": {}, "volume": {}, "mesh": {}}
    with ProcessPoolExecutor(5) as ex:
        for g, n, o in ex.map(job, jobs):
            res[g][n] = o
    summary = {g: {"runs": len(v), **{f"{r}_{k}": sum(o[k][f"{r}_right"] for o in v.values())
                                      for r in ("separation", "std") for k in ("valid", "all_pixels")}} for g, v in res.items()}
    sh = [o["auc_forward_reverse_by_label_shift_px"] for o in res["mesh"].values()]
    summary["mesh_label_shift"] = {str(s): {"reverse_is_ink_side": sum(d[str(s)][1] > d[str(s)][0] for d in sh),
                                            "ink_side_auc_change": [round(f(d[str(s)][1] - d["0"][1] for d in sh), 4) for f in (min, max)],
                                            "smallest_cost_of_wrong_side": round(min(d[str(s)][1] - d[str(s)][0] for d in sh), 4),
                                            "highest_blind_auc": round(max(d[str(s)][0] for d in sh), 4)} for s in SHIFTS}
    (ROOT / "runs/ink_side/rules_and_offset.json").write_text(json.dumps({"summary": summary, "runs": res}, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
