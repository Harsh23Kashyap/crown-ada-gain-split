"""Discriminating-power check on the development slice (baseline bounds only; no extension variant is computed).

The endpoint is a ratio of mean gains, S = mean(B_fa - B_ff) / mean(B_aa - B_ff). Its 95% half-width is
about 1.96 * SD(n_i - S d_i) / (sqrt(n) * mean(d)), with d_i the full gain. Assuming SD(n_i) <= SD(d_i) and S <= 1,
SD(n_i - S d_i) <= 2 SD(d_i), so n >= (1.96 * 2 * CV(d) / h)^2 for a half-width h.
"""
import json
import math

import numpy as np

from common import pkg_path, write_json_once

HALF_WIDTH = 0.10


def main():
    rows = [json.loads(line) for line in open(pkg_path("results/baseline/dev-bounds.jsonl"))]
    ff = np.array([r["fastlin"] for r in rows])
    aa = np.array([r["crown_ada"] for r in rows])
    gain = aa - ff
    cv = float(gain.std(ddof=1) / gain.mean())
    n_needed = math.ceil((1.96 * 2 * cv / HALF_WIDTH) ** 2)
    rel = aa / ff - 1.0
    record = {
        "dev_images": len(rows), "mean_gain": float(gain.mean()), "sd_gain": float(gain.std(ddof=1)),
        "cv_gain": cv, "half_width_target": HALF_WIDTH, "n_needed_for_share": n_needed,
        "ordering_sign_test_p_two_sided": float(2 * 0.5 ** len(rows)) if (gain > 0).all() else None,
        "relative_gain_mean": float(rel.mean()), "relative_gain_sd": float(rel.std(ddof=1)),
        "relative_gain_ci95_halfwidth_at_dev_n": float(1.96 * rel.std(ddof=1) / math.sqrt(len(rows))),
    }
    write_json_once("results/baseline/power-check.json", record)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
