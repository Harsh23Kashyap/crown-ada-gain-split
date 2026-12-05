"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
VARIANTS = {"ff": "fastlin/fastlin", "fa": "fastlin/ada", "af": "ada/fastlin", "aa": "ada/ada"}


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids or their order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")

    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    expect = {"images_used": summary["images_used"], "final_pass_share": summary["point"]["final_pass_share"],
              "final_pass_share_ci95": summary["final_pass_share_ci95"], "intermediate_share": summary["point"]["intermediate_share"]}
    if data["cohort"] != expect:
        problems.append("cohort block differs from results/extension/summary.json")

    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "extension", "bounds.jsonl"))]
    if [c["test_index"] for c in data["cases"]] != [r["test_index"] for r in rows]:
        problems.append("case list differs from bounds.jsonl in membership or order")
    for case, r in zip(data["cases"], rows):
        tag = f"case {r['test_index']}"
        if (case["label"], case["target"]) != (r["label"], r["target"]):
            problems.append(f"{tag}: label or target differs")
        if case["eps"] != {k: r[v] for k, v in VARIANTS.items()}:
            problems.append(f"{tag}: a certified radius differs")
        gap = r["ada/ada"] - r["fastlin/fastlin"]
        if case["final_pass_share"] != (r["fastlin/ada"] - r["fastlin/fastlin"]) / gap:
            problems.append(f"{tag}: final-pass share differs")
        if case["intermediate_share"] != (r["ada/fastlin"] - r["fastlin/fastlin"]) / gap:
            problems.append(f"{tag}: intermediate share differs")
        mech = r["mechanism_at_fastlin_eps"]
        if case["unstable_layer2"] != {"fastlin": mech["fastlin"][1]["unstable"], "ada": mech["ada"][1]["unstable"]}:
            problems.append(f"{tag}: unstable count differs")
        if case["width_layer2"] != {"fastlin": mech["fastlin"][1]["mean_width"], "ada": mech["ada"][1]["mean_width"]}:
            problems.append(f"{tag}: interval width differs")

    shares = [c["final_pass_share"] for c in data["cases"]]
    median = statistics.median(shares)
    want_default = min(data["cases"], key=lambda c: (abs(c["final_pass_share"] - median), c["test_index"]))["test_index"]
    want_compare = max(data["cases"], key=lambda c: c["final_pass_share"])["test_index"]
    if (data["default_case"], data["compare_case"]) != (want_default, want_compare):
        problems.append("default or comparison case does not follow the median and largest-share rule")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the projected body")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['cases'])} cases)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
