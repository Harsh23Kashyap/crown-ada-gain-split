"""Separately implemented validation of the sealed extension outputs.

Reads results/extension/, its receipt and run record, the development slice, the seal, the model weights and the
MNIST test files. Recomputes the primary endpoint S, its bootstrap interval, the secondary measures and every
reported count from the definitions in PROTOCOL.md, then plants corruptions and checks that each is rejected.
Imports nothing from src/ or scripts/. The cohort and target rule are rewritten from PROTOCOL.md (numpy
default_rng with seed 2018 for the permutation, seed equal to the test index for the target).

Usage: python3 validate/validate_extension.py [--write]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MNIST_DIR = os.environ.get("MNIST_DIR") or os.path.join(PKG, "..", "..", "cache", "datasets", "mnist")
OUT = "results/extension-validation.json"

COHORT_N, DEV_N, PERMUTATION_SEED = 95, 20, 2018
VARIANTS = ("fastlin/fastlin", "ada/ada", "fastlin/ada", "ada/fastlin")
RESAMPLES, BOOT_SEED = 2000, 12345
THRESHOLD, TIE = 0.75, (0.85, 1.15)
MAX_EXCLUDED, DISCORDANT_FLOOR, DISCORDANT_REL = 5, 10, 1e-6
HIDDEN_UNITS = 1024
REL = 1e-9
INPUTS = ("results/extension/bounds.jsonl", "results/extension/summary.json", "results/extension/progress.jsonl",
          "results/extension-run.json", "results/receipts/extension.json.gz", "results/baseline/dev-bounds.jsonl",
          "results/freeze.json", "results/model/mnist_3x1024.npz", "PROTOCOL.md", "FEASIBILITY.md")
MNIST_TEST = ("t10k-images-idx3-ubyte.gz", "t10k-labels-idx1-ubyte.gz")


def path(rel):
    return os.path.join(PKG, rel)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(rel):
    with open(path(rel)) as f:
        return [json.loads(line) for line in f if line.strip()]


def read_json(rel):
    with open(path(rel)) as f:
        return json.load(f)


def close(a, b, tol=REL):
    return abs(a - b) <= tol * max(abs(a), abs(b), 1e-300)


def mnist_test():
    with gzip.open(os.path.join(MNIST_DIR, MNIST_TEST[0])) as f:
        img = f.read()
    with gzip.open(os.path.join(MNIST_DIR, MNIST_TEST[1])) as f:
        lab = f.read()
    n, rows, cols = (int.from_bytes(img[o:o + 4], "big") for o in (4, 8, 12))
    x = np.frombuffer(img, np.uint8, offset=16).reshape(n, rows * cols).astype(np.float64) / 255.0 - 0.5
    return x, np.frombuffer(lab, np.uint8, offset=8).astype(np.int64)


def reference():
    """Expected development slice and cohort, recomputed from the weights and the test set."""
    x, y = mnist_test()
    with np.load(path("results/model/mnist_3x1024.npz"), allow_pickle=False) as d:
        n_layers = len([k for k in d.files if k.startswith("W")])
        weights = [d[f"W{i}"].astype(np.float64) for i in range(n_layers)]
        biases = [d[f"b{i}"].astype(np.float64) for i in range(n_layers)]
    h = x
    for i, (w, b) in enumerate(zip(weights, biases)):
        h = h @ w.T + b
        if i < n_layers - 1:
            h = np.maximum(h, 0.0)
    pred = h.argmax(axis=1)
    order = np.random.default_rng(PERMUTATION_SEED).permutation(len(x))
    correct = [int(i) for i in order if pred[i] == y[i]]
    return {"y": y, "dev": correct[:DEV_N], "cohort": correct[DEV_N:DEV_N + COHORT_N],
            "correct": int((pred == y).sum()), "hidden_layers": n_layers - 1}


def target_rule(index, label):
    others = [c for c in range(10) if c != label]
    return others[int(np.random.default_rng(index).integers(len(others)))]


def columns(rows):
    return [np.array([r[k] for r in rows], dtype=np.float64) for k in VARIANTS]


def bootstrap(ff, aa, fa, resamples, seed, per_draw=True):
    rng = np.random.default_rng(seed)
    n = len(ff)
    if per_draw:
        stats = []
        for _ in range(resamples):
            i = rng.integers(0, n, n)
            stats.append((fa[i] - ff[i]).mean() / (aa[i] - ff[i]).mean())
    else:
        i = rng.integers(0, n, (resamples, n))
        stats = (fa[i] - ff[i]).mean(axis=1) / (aa[i] - ff[i]).mean(axis=1)
    lo, hi = np.percentile(np.asarray(stats), [2.5, 97.5])
    return float(lo), float(hi)


def decide(lo, hi, excluded):
    if excluded > MAX_EXCLUDED:
        return "inconclusive"
    if TIE[0] <= lo and hi <= TIE[1]:
        return "tie"
    if hi < THRESHOLD:
        return "supported"
    if lo > THRESHOLD:
        return "not supported"
    return "inconclusive"


def sign_test(rows):
    diffs = [r["ada/ada"] - r["fastlin/fastlin"] for r in rows
             if abs(r["ada/ada"] - r["fastlin/fastlin"]) > DISCORDANT_REL * abs(r["fastlin/fastlin"])]
    n, k = len(diffs), sum(d > 0 for d in diffs)
    p = min(1.0, 2 * sum(math.comb(n, j) for j in range(min(k, n - k) + 1)) / 2 ** n) if n else 1.0
    return n, k, p


def content_checks(rows, summary, receipt_summary, progress, ref):
    """Every check that depends on the run's outputs; corruptions are planted into these inputs."""
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    last = ref["hidden_layers"] - 1
    check("row count equals the registered cohort size", len(rows) == COHORT_N, f"{len(rows)} rows, {COHORT_N} registered")
    idx = [r.get("test_index") for r in rows]
    check("test indices distinct", len(set(idx)) == len(idx), f"{len(set(idx))} distinct of {len(idx)}")
    check("cohort membership equals the recomputed positions 21 to 115", set(idx) == set(ref["cohort"]),
          f"{len(set(idx) & set(ref['cohort']))} of {len(ref['cohort'])} shared")
    check("cohort order equals the recomputed permutation order", idx == ref["cohort"],
          f"{sum(a == b for a, b in zip(idx, ref['cohort']))} of {len(ref['cohort'])} positions agree")
    check("split: no cohort image in the development slice", not set(idx) & set(ref["dev"]),
          f"{len(set(idx) & set(ref['dev']))} overlapping")
    labels_ok = [r["label"] == int(ref["y"][r["test_index"]]) for r in rows]
    check("labels equal the MNIST test labels", all(labels_ok), f"{sum(labels_ok)} of {len(rows)} agree")
    targets_ok = [r["target"] != r["label"] and r["target"] == target_rule(r["test_index"], int(ref["y"][r["test_index"]]))
                  for r in rows]
    check("targets follow the seeded rule and differ from the label", all(targets_ok), f"{sum(targets_ok)} of {len(rows)} agree")

    usable = [r for r in rows if all(np.isfinite(r[k]) and r[k] > 0 for k in VARIANTS)]
    excluded = len(rows) - len(usable)
    check("images and images_used match the rows", summary["images"] == len(rows) and summary["images_used"] == len(usable),
          f"rows {len(rows)}, usable {len(usable)}, excluded {excluded}")
    shape_ok = all(len(r["mechanism_at_fastlin_eps"][rule]) == ref["hidden_layers"]
                   and all(isinstance(s["unstable"], int) and 0 <= s["unstable"] <= HIDDEN_UNITS
                           and np.isfinite(s["mean_width"]) and s["mean_width"] >= 0
                           for s in r["mechanism_at_fastlin_eps"][rule])
                   for r in rows for rule in ("fastlin", "ada"))
    check("mechanism records: one per hidden layer, counts within 0 to 1024", shape_ok)
    first_same = sum(r["mechanism_at_fastlin_eps"]["fastlin"][0] == r["mechanism_at_fastlin_eps"]["ada"][0] for r in rows)
    check("identity: hidden layer 1 bounds do not depend on the relaxation rule", first_same == len(rows),
          f"{first_same} of {len(rows)} identical")

    ff, aa, fa, af = columns(usable)
    full = math.fsum(aa - ff) / len(usable)
    s = math.fsum(fa - ff) / len(usable) / full
    s2 = math.fsum(af - ff) / len(usable) / full
    lo, hi = bootstrap(ff, aa, fa, RESAMPLES, BOOT_SEED)
    lo2, hi2 = bootstrap(ff, aa, fa, 20000, BOOT_SEED + 1, per_draw=False)
    point = summary["point"]
    check("primary endpoint S recomputed", close(s, point["final_pass_share"]), f"{s:.12f} against {point['final_pass_share']:.12f}")
    check("intermediate-only share S' recomputed", close(s2, point["intermediate_share"]), f"{s2:.12f}")
    check("full gain recomputed", close(full, point["full_gain"]), f"{full:.12g}")
    rep_lo, rep_hi = summary["final_pass_share_ci95"]
    check("95% bootstrap interval recomputed (2,000 resamples, seed 12345)", close(lo, rep_lo) and close(hi, rep_hi),
          f"{lo:.6f} to {hi:.6f}")
    check("interval stable under another seed and 20,000 resamples (within 0.002)",
          abs(lo2 - rep_lo) < 0.002 and abs(hi2 - rep_hi) < 0.002, f"{lo2:.6f} to {hi2:.6f}")
    decision = decide(lo, hi, excluded)
    check("decision follows the registered rule", summary["decision"].split(":")[0] == decision, decision)

    n, k, p = sign_test(usable)
    gain = math.fsum(aa / ff - 1) / len(usable)
    o = summary["ordering"]
    check("ordering counts recomputed", (o["discordant"], o["ada_above"]) == (n, k), f"{k} of {n} discordant above")
    check("sign test p recomputed", close(p, o["sign_test_p_two_sided"]), f"{p:.6g}")
    check("ordering inconclusive flag", o["inconclusive"] == (n < DISCORDANT_FLOOR), f"floor {DISCORDANT_FLOOR}")
    check("mean relative gain recomputed", close(gain, o["mean_relative_gain"]), f"{gain:.12f}")
    mech = {rule: {"mean_unstable_last_hidden": float(np.mean([r["mechanism_at_fastlin_eps"][rule][last]["unstable"] for r in rows])),
                   "mean_width_last_hidden": float(np.mean([r["mechanism_at_fastlin_eps"][rule][last]["mean_width"] for r in rows]))}
            for rule in ("fastlin", "ada")}
    check("mechanism means recomputed", all(close(mech[r][m], summary["mechanism"][r][m]) for r in mech for m in mech[r]),
          json.dumps(mech))
    check("summary equals the summary printed in the receipt", summary == receipt_summary)
    check("progress log: 95 lines, done 1 to 95 in order",
          [p_["done"] for p_ in progress] == list(range(1, len(rows) + 1)) and all(p_["of"] == len(rows) for p_ in progress),
          f"{len(progress)} lines")
    recomputed = {"primary_endpoint": s, "primary_endpoint_ci95": [lo, hi], "intermediate_share": s2,
                  "interaction": 1 - s - s2, "full_gain": full, "decision": decision,
                  "images": len(rows), "images_used": len(usable), "excluded": excluded,
                  "ordering": {"discordant": n, "ada_above": k, "sign_test_p_two_sided": p, "mean_relative_gain": gain},
                  "mechanism_hidden_layer_2": mech, "hidden_layer_1_identical": first_same,
                  "interval_other_seed_20000": [lo2, hi2]}
    return checks, recomputed


def file_checks(ref):
    checks = []
    seal = read_json("results/freeze.json")
    bad = [rel for rel, digest in seal["files"].items() if not os.path.exists(path(rel)) or sha256(path(rel)) != digest]
    checks.append({"name": "seal: every sealed file matches results/freeze.json", "ok": not bad,
                   "detail": f"{len(seal['files']) - len(bad)} of {len(seal['files'])} match"})
    with open(path("FEASIBILITY.md")) as f:
        pinned = dict(re.findall(r"^\| (\S+\.gz) \| ([0-9a-f]{64}) \|", f.read(), flags=re.M))
    mnist_ok = all(sha256(os.path.join(MNIST_DIR, n)) == pinned.get(n) for n in MNIST_TEST)
    checks.append({"name": "MNIST test files match the sha256 pinned in FEASIBILITY.md", "ok": mnist_ok,
                   "detail": f"{len(pinned)} pinned"})
    checks.append({"name": "model accuracy equals the reported 9,803 of 10,000", "ok": ref["correct"] == 9803,
                   "detail": f"{ref['correct']} of 10000"})
    run = read_json("results/extension-run.json")
    checks.append({"name": "run record: ran, exit 0, outputs present",
                   "ok": run.get("ran") is True and run.get("exit_code") == 0 and all(os.path.exists(path(o)) for o in run["outputs"])})
    dev = [r["test_index"] for r in read_jsonl("results/baseline/dev-bounds.jsonl")]
    checks.append({"name": "development slice equals the recomputed positions 1 to 20", "ok": dev == ref["dev"],
                   "detail": f"{sum(a == b for a, b in zip(dev, ref['dev']))} of {DEV_N}"})
    return checks


def corruptions(rows, summary, ref):
    def swap(rs, sm):
        rs[0], rs[1] = rs[1], rs[0]

    def score(rs, sm):
        rs[40]["fastlin/ada"] *= 1.01

    def membership(rs, sm):
        new = ref["dev"][0]
        label = int(ref["y"][new])
        rs[10].update(test_index=new, label=label, target=target_rule(new, label))

    def flip(rs, sm):
        r = rs[25]
        r["label"] = next(c for c in ((r["label"] + 1) % 10, (r["label"] + 2) % 10) if c != r["target"])

    def drop(rs, sm):
        del rs[60]

    def summary_edit(rs, sm):
        sm["point"]["final_pass_share"] += 0.001

    return [("reorder: swap the first two cohort rows", swap),
            ("score change: one image's fastlin/ada bound up 1%", score),
            ("membership change: one cohort image replaced by a development image", membership),
            ("label flip: one row's label moved to another class", flip),
            ("membership change: one row dropped", drop),
            ("score change: reported S moved by 0.001 in summary.json", summary_edit)]


def main():
    write = "--write" in sys.argv[1:]
    if write and os.path.exists(path(OUT)):
        print(f"refusing to overwrite {OUT}")
        return 2
    rows = read_jsonl("results/extension/bounds.jsonl")
    summary = read_json("results/extension/summary.json")
    progress = read_jsonl("results/extension/progress.jsonl")
    with gzip.open(path("results/receipts/extension.json.gz")) as f:
        receipt = json.loads(f.read())
    receipt_summary = json.loads(receipt["stdout"])
    ref = reference()
    checks = file_checks(ref)
    checks.append({"name": "receipt: return code 0, no timeout, empty stderr",
                   "ok": receipt["returncode"] == 0 and not receipt["timed_out"] and receipt["stderr"] == ""})
    content, recomputed = content_checks(rows, summary, receipt_summary, progress, ref)
    checks += content
    tests = []
    for name, plant in corruptions(rows, summary, ref):
        rs, sm = copy.deepcopy(rows), copy.deepcopy(summary)
        plant(rs, sm)
        failed = [c["name"] for c in content_checks(rs, sm, receipt_summary, progress, ref)[0] if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    record = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": {**{rel: sha256(path(rel)) for rel in INPUTS},
                         **{f"cache/datasets/mnist/{n}": sha256(os.path.join(MNIST_DIR, n)) for n in MNIST_TEST}},
              "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
              "not_checked": ["per-image certified bounds were not recomputed here (the clean rerun covers that)",
                              "agreement with the released code or auto_LiRPA on the same weights"]}
    text = json.dumps(record, indent=1) + "\n"
    if write:
        with open(path(OUT), "x") as f:
            f.write(text)
    print(text if not write else f"wrote {OUT}: passed {record['passed']}, "
          f"{sum(c['ok'] for c in checks)} of {len(checks)} checks, "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
