"""Score both depth directions of ink-sdk runs against human ink labels, and draw them side by side (docs/38).

  python tools/ink_side_check.py score  --out runs/ink_side/scores.json
  python tools/ink_side_check.py figure --out runs/ink_side

`score` reads each run folder's `probability.npy` (planes in stored order, "forward") and `probability_reverse.npy`,
and reports for each: AUC inside the labels' supervision mask, a 95 % interval from a spatial block bootstrap
(256 px blocks, 2,000 draws), which map the receipt calls `primary`, and the spread (std over valid pixels) that
ink-sdk's receipt records. Paired differences use the same draws, so they are comparable between models.

Folders (made by the commands in docs/38):
  runs/c1_headroom/<segment>/<model>/   ink-sdk on the open-label surface volumes (team plane order)
  runs/dec_direction/mesh_<name>/<model>/  ink-sdk on the stacks ink-sdk itself rendered from five meshes
"""
from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "data/ink_9um/labels/openlabels9/_npy"
VOLUME_RUNS = ROOT / "runs/c1_headroom"
MESH_RUNS = ROOT / "runs/dec_direction"
MODELS = {"reader_v3": "Reader V3", "argus_v3": "Argus V3", "rectina_m4": "Rectina m4", "reader_v4": "Reader V4",
          "studio": "Studio"}
SEGMENTS = {"pherc0841-w00": "PHerc0841 w00", "pherc0841-ag144": "PHerc0841 ag144",
            "pherc0841-ag174": "PHerc0841 ag174", "pherc0009b-ag055": "PHerc0009B ag055",
            "pherc0500p2-s1": "PHerc0500P2 s1"}
# mesh renders: label segment, full render canvas (h, w) = 20 px per mesh point, folder of ink-sdk's render
MESHES = {"mesh-w00": ("pherc0841-w00", (4220, 4760), "data/a_lite/PHerc0841_w00/_ink_sdk_real/render_mesh_pr44/render"),
          "mesh-ag144": ("pherc0841-ag144", (4640, 4720), "runs/dec_direction/renders/ag144/render"),
          "mesh-ag174": ("pherc0841-ag174", (3760, 4900), "runs/dec_direction/renders/ag174/render"),
          "mesh-s1": ("pherc0500p2-s1", (5880, 3300), "runs/dec_direction/renders/s1/render"),
          "mesh-ag055": ("pherc0009b-ag055", (7040, 5700), "runs/dec_direction/renders/ag055/render")}
BLOCK, DRAWS, BINS = 256, 2000, 2048


def run_dir(segment: str, model: str) -> Path:
    if segment in MESHES:
        return MESH_RUNS / segment.replace("-", "_") / ("v3" if (segment, model) == ("mesh-w00", "reader_v3") else model)
    return VOLUME_RUNS / segment / model


def labels(segment: str) -> tuple[np.ndarray, np.ndarray]:
    name = MESHES[segment][0] if segment in MESHES else segment
    ink, sup = (np.load(LABELS / f"{name}_{k}.npy") > 0 for k in ("inklabels", "supervision"))
    if segment in MESHES:  # labels to the native render canvas (nearest), then ink-sdk's auto-crop
        (h, w), folder = MESHES[segment][1:]
        yy = ((np.arange(h) + 0.5) * ink.shape[0] / h).astype(int)
        xx = ((np.arange(w) + 0.5) * ink.shape[1] / w).astype(int)
        c = json.loads((ROOT / folder / "RENDER_RECEIPT.json").read_text(encoding="utf-8"))["canvas_rect"]
        ink, sup = (a[np.ix_(yy, xx)][c["y"]:c["y"] + c["height"], c["x"]:c["x"] + c["width"]] for a in (ink, sup))
    return ink, sup


def maps(segment: str, model: str) -> dict[str, np.ndarray]:
    d = run_dir(segment, model)
    return {"forward": np.load(d / "probability.npy", mmap_mode="r"),
            "reverse": np.load(d / "probability_reverse.npy", mmap_mode="r")}


def exact_auc(score: np.ndarray, y: np.ndarray) -> float:
    from scipy.stats import rankdata

    r, n1 = rankdata(score), int(y.sum())
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1)))


def hist_auc(pos: np.ndarray, neg: np.ndarray) -> np.ndarray:
    below = np.cumsum(neg, -1) - neg
    return (pos * (below + 0.5 * neg)).sum(-1) / (pos.sum(-1) * neg.sum(-1))


def score_segment(segment: str) -> dict:
    ink, sup = labels(segment)
    yy, xx = np.nonzero(sup)
    y = ink[sup]
    _, block = np.unique((yy // BLOCK) * 100000 + xx // BLOCK, return_inverse=True)
    nb = int(block.max()) + 1
    weights = np.random.default_rng(0).multinomial(nb, np.full(nb, 1 / nb), size=DRAWS).astype(np.float64)
    out = {"supervised_px": int(sup.sum()), "ink_px": int(y.sum()), "blocks": nb, "models": {}, "vs_reader_v3": {}}
    draws = {}
    for model in MODELS:
        receipt = json.loads((run_dir(segment, model) / "INK_SDK_RECEIPT.json").read_text(encoding="utf-8"))
        row = {"ink_sdk_primary": receipt["primary"], "checkpoint_sha256": receipt["checkpoint"]["sha256"]}
        for side, m in maps(segment, model).items():
            if m.shape != sup.shape:
                raise SystemExit(f"{segment}/{model}/{side}: map {m.shape} is not on the label canvas {sup.shape}")
            v = np.asarray(m)[sup].astype(np.float32)
            q = np.minimum(((v - v.min()) / (np.ptp(v) + 1e-12) * BINS).astype(int), BINS - 1)
            pos, neg = (np.bincount(block[y == c] * BINS + q[y == c], minlength=nb * BINS).reshape(nb, BINS)
                        .astype(np.float64) for c in (True, False))
            draws[model, side] = hist_auc(weights @ pos, weights @ neg)
            row[side] = {"auc": round(exact_auc(v, y), 4),
                         "ci95": [round(float(z), 3) for z in np.percentile(draws[model, side], [2.5, 97.5])],
                         "std": round(receipt["liveness"][side]["metrics"]["std"], 4)}
        row["ink_side"] = max(("forward", "reverse"), key=lambda s: row[s]["auc"])
        row["primary_is_ink_side"] = row["ink_sdk_primary"] == row["ink_side"]
        row["wider_side"] = max(("forward", "reverse"), key=lambda s: row[s]["std"])
        out["models"][model] = row
    side = out["models"]["reader_v3"]["ink_side"]
    for model in list(MODELS)[1:]:
        d = draws[model, side] - draws["reader_v3", side]
        out["vs_reader_v3"][model] = {
            "auc_diff": round(out["models"][model][side]["auc"] - out["models"]["reader_v3"][side]["auc"], 4),
            "ci95": [round(float(z), 4) for z in np.percentile(d, [2.5, 97.5])]}
    return out


def densest_window(segment: str, size: int) -> tuple[int, int]:
    """Top-left of the size x size window holding most labelled ink (64 px steps): a rule, not a pick by eye."""
    ink, sup = labels(segment)
    c = np.pad(np.cumsum(np.cumsum((ink & sup).astype(np.int64), 0), 1), ((1, 0), (1, 0)))
    ys, xs = (np.arange(0, n - size + 1, 64) for n in ink.shape)
    s = c[np.ix_(ys + size, xs + size)] - c[np.ix_(ys, xs + size)] - c[np.ix_(ys + size, xs)] + c[np.ix_(ys, xs)]
    i, j = np.unravel_index(int(s.argmax()), s.shape)
    return int(ys[i]), int(xs[j])


def draw(rows: list, columns: list, scores: dict, out: Path, size: int) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(len(rows), len(columns), figsize=(3.3 * len(columns), 3.55 * len(rows)), squeeze=False)
    for i, (segment, name) in enumerate(rows):
        y0, x0 = densest_window(segment, size)
        win = np.s_[y0:y0 + size, x0:x0 + size]
        ink, sup = labels(segment)
        for j, (title, model, pick) in enumerate(columns):
            ax = axes[i, j]
            ax.set_xticks([]), ax.set_yticks([])
            if model is None:
                ax.imshow(np.where(sup[win], np.where(ink[win], 1.0, 0.25), 0.0), cmap="gray", vmin=0, vmax=1)
                note = "white: ink, dark grey: no ink, black: unlabelled"
            else:
                row = scores[segment]["models"][model]
                side = row["ink_sdk_primary"] if pick == "default" else row["ink_side"]
                ax.imshow(np.asarray(maps(segment, model)[side][win]), cmap="gray", vmin=0, vmax=1)
                note = f"{side} map, AUC {row[side]['auc']:.2f}"
            ax.set_xlabel(note, fontsize=8.5)
            if i == 0:
                ax.set_title(title, fontsize=10.5)
            if j == 0:
                ax.set_ylabel(name, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(out, dpi=150, pil_kwargs={"quality": 88})
    plt.close(fig)
    print(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("score")
    a.add_argument("--out", type=Path, required=True)
    a.add_argument("--only", nargs="*", choices=[*SEGMENTS, *MESHES], help="score only these")
    b = sub.add_parser("figure")
    b.add_argument("--out", type=Path, required=True, help="folder that holds scores.json")
    b.add_argument("--size", type=int, default=1000)
    args = ap.parse_args()
    if args.cmd == "score":
        names = args.only or [*SEGMENTS, *MESHES]
        with ProcessPoolExecutor(3) as pool:
            res = dict(zip(names, pool.map(score_segment, names)))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
        for s, r in res.items():
            for m, v in r["models"].items():
                print(f"{s:18s}{m:11s} fwd {v['forward']['auc']:.4f} rev {v['reverse']['auc']:.4f} "
                      f"primary={v['ink_sdk_primary']} ok={v['primary_is_ink_side']} wider={v['wider_side']}")
        return
    scores = json.loads((args.out / "scores.json").read_text(encoding="utf-8"))
    three = [(s, SEGMENTS[s]) for s in ("pherc0841-w00", "pherc0009b-ag055", "pherc0500p2-s1")]
    draw(three, [("Human labels", None, None), ("Before: Studio, default map", "studio", "default"),
                 ("After: Studio, ink side", "studio", "ink"), ("Reader V3, ink side", "reader_v3", "ink")],
         scores, args.out / "team_volumes_before_after.jpg", args.size)
    draw([("mesh-w00", "PHerc0841 w00, mesh"), ("mesh-ag055", "PHerc0009B ag055, mesh"),
          ("mesh-s1", "PHerc0500P2 s1, mesh")],
         [("Human labels", None, None), ("Before: Reader V3, default map", "reader_v3", "default"),
          ("After: Reader V3, ink side", "reader_v3", "ink"), ("Studio, default map", "studio", "default")],
         scores, args.out / "mesh_render_before_after.jpg", args.size)
    draw(three, [("Human labels", None, None)] + [(n, m, "ink") for m, n in MODELS.items()],
         scores, args.out / "five_models_ink_side.jpg", args.size)


if __name__ == "__main__":
    main()
