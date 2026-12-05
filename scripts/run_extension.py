"""Sealed extension run: split CROWN-Ada's gain over Fast-Lin into the intermediate-bound and final-pass parts.

Four variants per image, named <intermediate rule>/<final rule>: fastlin/fastlin (Fast-Lin), ada/ada (CROWN-Ada),
fastlin/ada and ada/fastlin. Refuses to start if the seal is broken or any output already exists.
"""
import json
import math
import os
import sys
import time

import numpy as np

from common import MODEL, PKG, append_progress, check_seal, open_new, pkg_path, write_json_once
from src import cohort, crown, mlp, mnist

EVAL_N = 95
Q = 1  # dual of l_inf
VARIANTS = (("fastlin", "fastlin"), ("ada", "ada"), ("fastlin", "ada"), ("ada", "fastlin"))
OUT_DIR = "results/extension"
BOOTSTRAP = {"resamples": 2000, "seed": 12345}
THRESHOLD = 0.75
TIE_MARGIN = (0.85, 1.15)
MAX_EXCLUDED = 5
DISCORDANT_FLOOR = 10


def preflight(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results/freeze.json")):
        return ["no seal: results/freeze.json is missing"]
    problems = check_seal(pkg)
    for rel in (OUT_DIR, "results/extension-run.json"):
        if os.path.exists(os.path.join(pkg, rel)):
            problems.append(f"output exists, refusing to overwrite: {rel}")
    return problems


def share(rows, idx=None):
    rows = rows if idx is None else [rows[i] for i in idx]
    ff = np.array([r["fastlin/fastlin"] for r in rows])
    aa = np.array([r["ada/ada"] for r in rows])
    fa = np.array([r["fastlin/ada"] for r in rows])
    af = np.array([r["ada/fastlin"] for r in rows])
    full = (aa - ff).mean()
    return {"final_pass_share": float((fa - ff).mean() / full),
            "intermediate_share": float((af - ff).mean() / full),
            "full_gain": float(full)}


def ordering(rows):
    """Sign test of CROWN-Ada against Fast-Lin over images whose bounds differ by more than 1e-6 relative."""
    diff = [r["ada/ada"] - r["fastlin/fastlin"] for r in rows
            if abs(r["ada/ada"] - r["fastlin/fastlin"]) > 1e-6 * abs(r["fastlin/fastlin"])]
    n, k = len(diff), sum(d > 0 for d in diff)
    tail = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n if n else 1.0
    return {"discordant": n, "ada_above": k, "sign_test_p_two_sided": min(1.0, 2 * tail),
            "inconclusive": n < DISCORDANT_FLOOR,
            "mean_relative_gain": float(np.mean([r["ada/ada"] / r["fastlin/fastlin"] - 1 for r in rows]))}


def usable(rows):
    keys = [f"{i}/{f}" for i, f in VARIANTS]
    return [r for r in rows if all(np.isfinite(r[k]) and r[k] > 0 for k in keys)]


def decide(lo, hi, excluded=0):
    if excluded > MAX_EXCLUDED:
        return "inconclusive: too many images without a finite positive bound"
    if TIE_MARGIN[0] <= lo and hi <= TIE_MARGIN[1]:
        return "tie: the final pass carries the whole gain within the margin"
    if hi < THRESHOLD:
        return "supported: intermediate bounds carry a material share"
    if lo > THRESHOLD:
        return "not supported: the final pass carries most of the gain"
    return "inconclusive"


def main():
    problems = preflight()
    if problems:
        print("refusing to run:", *problems, sep="\n  ")
        return 2
    started = time.time()
    weights, biases = mlp.load(pkg_path(MODEL))
    x, y = mnist.load("test")
    images = cohort.evaluation_cohort(weights, biases, x, y, EVAL_N)
    os.makedirs(pkg_path(OUT_DIR))
    rows = []
    with open_new(pkg_path(f"{OUT_DIR}/bounds.jsonl")) as f:
        for n, i in enumerate(images, 1):
            label, target = int(y[i]), cohort.target_for(i, int(y[i]))
            row = {"test_index": i, "label": label, "target": target}
            for inter, final in VARIANTS:
                row[f"{inter}/{final}"] = crown.certified_eps(weights, biases, x[i], Q, label, target, inter, final)
            eps_ff = row["fastlin/fastlin"]
            row["mechanism_at_fastlin_eps"] = {
                rule: crown.unstable_stats(weights, biases, x[i], eps_ff, Q, rule) for rule in crown.RULES}
            rows.append(row)
            f.write(json.dumps(row) + "\n")
            append_progress(pkg_path(f"{OUT_DIR}/progress.jsonl"),
                            {"done": n, "of": len(images), "seconds": round(time.time() - started, 1)})
    kept = usable(rows)
    point = share(kept)
    rng = np.random.default_rng(BOOTSTRAP["seed"])
    boot = np.array([share(kept, rng.integers(0, len(kept), len(kept)))["final_pass_share"]
                     for _ in range(BOOTSTRAP["resamples"])])
    lo, hi = (float(v) for v in np.percentile(boot, [2.5, 97.5]))
    last = len(weights) - 2
    mech = {rule: {
        "mean_unstable_last_hidden": float(np.mean([r["mechanism_at_fastlin_eps"][rule][last]["unstable"] for r in rows])),
        "mean_width_last_hidden": float(np.mean([r["mechanism_at_fastlin_eps"][rule][last]["mean_width"] for r in rows]))}
        for rule in crown.RULES}
    summary = {"images": len(rows), "images_used": len(kept), "point": point, "final_pass_share_ci95": [lo, hi],
               "decision": decide(lo, hi, len(rows) - len(kept)), "mechanism": mech,
               "ordering": ordering(kept),
               "seconds": round(time.time() - started, 1)}
    write_json_once(f"{OUT_DIR}/summary.json", summary)
    write_json_once("results/extension-run.json", {
        "ran": True, "exit_code": 0, "outputs": [f"{OUT_DIR}/bounds.jsonl", f"{OUT_DIR}/summary.json"]})
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
