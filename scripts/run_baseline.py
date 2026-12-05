"""Development-slice baseline: Fast-Lin against CROWN-Ada certified l_inf bounds, random targets, same model."""
import json
import time

import numpy as np

from common import MODEL, append_progress, open_new, pkg_path, write_json_once
from src import cohort, crown, mlp, mnist

Q = 1  # dual of l_inf


def main():
    weights, biases = mlp.load(pkg_path(MODEL))
    x, y = mnist.load("test")
    dev = cohort.dev_slice(weights, biases, x, y)
    out = pkg_path("results/baseline/dev-bounds.jsonl")
    progress = pkg_path("results/baseline/progress.jsonl")
    rows = []
    with open_new(out) as f:
        for n, i in enumerate(dev, 1):
            label, target = int(y[i]), cohort.target_for(i, int(y[i]))
            row = {"test_index": i, "label": label, "target": target}
            for name, rule in (("fastlin", "fastlin"), ("crown_ada", "ada")):
                t0 = time.time()
                row[name] = crown.certified_eps(weights, biases, x[i], Q, label, target, rule, rule)
                row[f"{name}_seconds"] = round(time.time() - t0, 3)
            rows.append(row)
            f.write(json.dumps(row) + "\n")
            append_progress(progress, {"done": n, "of": len(dev), "test_index": i})
    fl = np.array([r["fastlin"] for r in rows])
    ada = np.array([r["crown_ada"] for r in rows])
    summary = {
        "images": len(rows), "norm": "linf", "targets": "random",
        "mean_fastlin": float(fl.mean()), "mean_crown_ada": float(ada.mean()),
        "improvement_of_means": float(ada.mean() / fl.mean() - 1.0),
        "images_ada_above_fastlin": int((ada > fl).sum()), "images_ada_below_fastlin": int((ada < fl).sum()),
        "median_per_image_ratio": float(np.median(ada / fl)),
        "mean_seconds_fastlin": float(np.mean([r["fastlin_seconds"] for r in rows])),
        "mean_seconds_crown_ada": float(np.mean([r["crown_ada_seconds"] for r in rows])),
    }
    write_json_once("results/baseline/summary.json", summary)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
