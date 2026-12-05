"""Check a case export from the study page against the projected data and the validated per-image file.

Usage: python3 website/tools/check_export.py <export.json>. Exit 0 when every value ties back; exit 1 otherwise.
"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
VARIANTS = {"ff": "fastlin/fastlin", "fa": "fastlin/ada", "af": "ada/fastlin", "aa": "ada/ada"}


def projected_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path)), rel
    raise SystemExit("FAIL no data.json in website/dist or website/public: run npm run build first")


def main(path):
    export = json.load(open(path))
    data, data_rel = projected_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append(f"{data_rel} does not match its own data_sha256")
    if export.get("schema") != 1 or export.get("kind") != "crown-split-cases":
        problems.append("not a case export (schema 1, kind crown-split-cases)")
    if export.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the projected data, so the export came from other data")
    if export.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not export.get("claim_ids") or not set(export["claim_ids"]) <= known:
        problems.append(f"claim_ids missing or unknown: {export.get('claim_ids')}")

    by_index = {c["test_index"]: c for c in data["cases"]}
    raw = {}
    bounds = os.path.join(PKG, "results", "extension", "bounds.jsonl")
    if os.path.exists(bounds):
        raw = {r["test_index"]: r for r in map(json.loads, open(bounds))}
    cases = export.get("cases") or []
    if not 1 <= len(cases) <= 2:
        problems.append("an export holds the selected case and at most one comparison case")
    for case in cases:
        idx = case.get("test_index")
        src = by_index.get(idx)
        if src is None:
            problems.append(f"test image {idx} is not in the 95-image cohort")
            continue
        for key in ("label", "target", "eps", "final_pass_share", "intermediate_share", "unstable_layer2", "width_layer2"):
            if case.get(key) != src[key]:
                problems.append(f"test image {idx}: {key} differs from the projected data")
        eps = case.get("eps", {})
        if raw and eps != {k: raw[idx][v] for k, v in VARIANTS.items()}:
            problems.append(f"test image {idx}: certified radii differ from results/extension/bounds.jsonl")
        try:
            gap = eps["aa"] - eps["ff"]
            if abs((eps["fa"] - eps["ff"]) / gap - case["final_pass_share"]) > 1e-12:
                problems.append(f"test image {idx}: final-pass share does not follow from its radii")
            if abs((eps["af"] - eps["ff"]) / gap - case["intermediate_share"]) > 1e-12:
                problems.append(f"test image {idx}: intermediate share does not follow from its radii")
        except (KeyError, TypeError, ZeroDivisionError):
            problems.append(f"test image {idx}: radii incomplete")

    for p in problems:
        print("FAIL", p)
    if problems:
        sys.exit(1)
    print(f"export ok: {len(cases)} case(s) {[c['test_index'] for c in cases]} tie back to {data_rel}"
          f"{' and results/extension/bounds.jsonl' if raw else ''}; claims {', '.join(export['claim_ids'])}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
