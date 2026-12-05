"""Write public/data.json from validated results only. Fails if a validation did not pass, an input hash changed or the rerun did not match."""
import hashlib
import json
import os
import statistics

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SHARED_CACHE = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
VARIANTS = {"ff": "fastlin/fastlin", "fa": "fastlin/ada", "af": "ada/fastlin", "aa": "ada/ada"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def check_validations():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    checked, skipped = 0, []
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            # MNIST lives in the shared cache beside the projects folder; it is absent from a batch copy.
            path = os.path.join(SHARED_CACHE if rel.startswith("cache/") else PKG, rel)
            if rel.startswith("cache/") and not os.path.exists(path):
                skipped.append(rel)
                continue
            assert sha256(path) == digest, f"{rel} changed after {name}"
            checked += 1
    rerun = load("results/rerun.json")
    assert rerun["matched"] is True, "clean rerun did not match"
    return checked, skipped


def case_rows():
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "bounds.jsonl"))]
    cases = []
    for r in rows:
        eps = {k: r[v] for k, v in VARIANTS.items()}
        gap = eps["aa"] - eps["ff"]
        assert gap > 0, f"test image {r['test_index']}: CROWN-Ada not above Fast-Lin"
        mech = r["mechanism_at_fastlin_eps"]
        cases.append({
            "test_index": r["test_index"], "label": r["label"], "target": r["target"], "eps": eps,
            "final_pass_share": (eps["fa"] - eps["ff"]) / gap,
            "intermediate_share": (eps["af"] - eps["ff"]) / gap,
            "unstable_layer2": {"fastlin": mech["fastlin"][1]["unstable"], "ada": mech["ada"][1]["unstable"]},
            "width_layer2": {"fastlin": mech["fastlin"][1]["mean_width"], "ada": mech["ada"][1]["mean_width"]},
        })
    return cases


def main():
    checked, skipped = check_validations()
    claims = load("claims.json")["claims"]
    values = {c["id"]: c["display_values"] for c in claims}
    summary = load("results/extension/summary.json")
    cohort = {
        "images_used": summary["images_used"],
        "final_pass_share": summary["point"]["final_pass_share"],
        "final_pass_share_ci95": summary["final_pass_share_ci95"],
        "intermediate_share": summary["point"]["intermediate_share"],
    }
    # The chart labels these cohort marks, so each rounded value must be one claims.json already shows.
    assert f"{cohort['final_pass_share']:.4f}" in values["C1"]
    assert all(f"{v:.4f}" in values["C1"] for v in cohort["final_pass_share_ci95"])
    assert f"{cohort['intermediate_share']:.4f}" in values["C4"]
    cases = case_rows()
    assert len(cases) == cohort["images_used"]
    median = statistics.median(c["final_pass_share"] for c in cases)
    default_case = min(cases, key=lambda c: (abs(c["final_pass_share"] - median), c["test_index"]))["test_index"]
    compare_case = max(cases, key=lambda c: c["final_pass_share"])["test_index"]
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "cohort": cohort, "cases": cases, "default_case": default_case, "compare_case": compare_case,
        "sources": {"cases": "results/extension/bounds.jsonl", "cohort": "results/extension/summary.json",
                    "validation": "results/extension-validation.json", "rerun": "results/rerun.json"},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), f"({len(cases)} cases; {checked} input hashes checked; not present here: {', '.join(skipped) or 'none'})")


if __name__ == "__main__":
    main()
