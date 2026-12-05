"""Compare the clean rerun in results/rerun/ with the first run in results/extension/ under PROTOCOL.md's rules.

Same machine: every certified epsilon within 1e-9 relative, S equal to 4 decimals. Identities (test index, label,
target), unstable-neuron counts, counts and the decision must be equal; interval widths within 1e-9 relative.
Timings are excluded. Writes results/rerun.json once (--write); without it, prints the record.
"""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST, RERUN = "results/extension", "results/rerun/extension"
VARIANTS = ("fastlin/fastlin", "ada/ada", "fastlin/ada", "ada/fastlin")
REL = 1e-9


def path(rel):
    return os.path.join(PKG, rel)


def load(directory):
    with open(path(f"{directory}/bounds.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(path(f"{directory}/summary.json")) as f:
        return rows, json.load(f)


def reldiff(a, b):
    return abs(a - b) / max(abs(a), abs(b), 1e-300)


def main():
    write = "--write" in sys.argv[1:]
    if write and os.path.exists(path("results/rerun.json")):
        print("refusing to overwrite results/rerun.json")
        return 2
    rows1, sum1 = load(FIRST)
    rows2, sum2 = load(RERUN)
    diffs, max_rel = [], {"certified_eps": 0.0, "mean_width": 0.0, "summary_floats": 0.0}
    if len(rows1) != len(rows2):
        diffs.append(f"row count {len(rows1)} against {len(rows2)}")
    for n, (a, b) in enumerate(zip(rows1, rows2)):
        for k in ("test_index", "label", "target"):
            if a[k] != b[k]:
                diffs.append(f"row {n} {k}: {a[k]} against {b[k]}")
        for k in VARIANTS:
            d = reldiff(a[k], b[k])
            max_rel["certified_eps"] = max(max_rel["certified_eps"], d)
            if d > REL:
                diffs.append(f"row {n} {k}: {a[k]!r} against {b[k]!r}")
        for rule in ("fastlin", "ada"):
            for layer, (s1, s2) in enumerate(zip(a["mechanism_at_fastlin_eps"][rule], b["mechanism_at_fastlin_eps"][rule])):
                if s1["unstable"] != s2["unstable"]:
                    diffs.append(f"row {n} {rule} layer {layer + 1} unstable: {s1['unstable']} against {s2['unstable']}")
                d = reldiff(s1["mean_width"], s2["mean_width"])
                max_rel["mean_width"] = max(max_rel["mean_width"], d)
                if d > REL:
                    diffs.append(f"row {n} {rule} layer {layer + 1} mean_width: {s1['mean_width']!r} against {s2['mean_width']!r}")
    s1, s2 = sum1["point"]["final_pass_share"], sum2["point"]["final_pass_share"]
    if round(s1, 4) != round(s2, 4):
        diffs.append(f"S to 4 decimals: {s1:.4f} against {s2:.4f}")
    for k in ("images", "images_used", "decision"):
        if sum1[k] != sum2[k]:
            diffs.append(f"summary {k}: {sum1[k]!r} against {sum2[k]!r}")
    for k in ("discordant", "ada_above", "inconclusive"):
        if sum1["ordering"][k] != sum2["ordering"][k]:
            diffs.append(f"ordering {k}: {sum1['ordering'][k]!r} against {sum2['ordering'][k]!r}")
    floats = [(f"point.{k}", sum1["point"][k], sum2["point"][k]) for k in sum1["point"]]
    floats += [(f"final_pass_share_ci95[{i}]", a, b) for i, (a, b) in enumerate(zip(sum1["final_pass_share_ci95"], sum2["final_pass_share_ci95"]))]
    floats += [(f"mechanism.{r}.{m}", sum1["mechanism"][r][m], sum2["mechanism"][r][m]) for r in sum1["mechanism"] for m in sum1["mechanism"][r]]
    floats += [(f"ordering.{k}", sum1["ordering"][k], sum2["ordering"][k]) for k in ("sign_test_p_two_sided", "mean_relative_gain")]
    for name, a, b in floats:
        d = reldiff(a, b)
        max_rel["summary_floats"] = max(max_rel["summary_floats"], d)
        if d > REL:
            diffs.append(f"summary {name}: {a!r} against {b!r}")
    with gzip.open(path("results/receipts/rerun.json.gz")) as f:
        receipt = json.loads(f.read())
    with open(path("results/rerun/extension-run.json")) as f:
        run = json.load(f)
    if receipt["returncode"] != 0 or receipt["timed_out"] or receipt["stderr"]:
        diffs.append(f"rerun receipt: returncode {receipt['returncode']}, stderr {receipt['stderr'][-200:]!r}")
    with open(path("results/logs/rerun-console.log")) as f:
        console = f.read().split("\n")
    record = {
        "label": "clean rerun",
        "environment": ("the same locked environment (environment/.venv from uv.lock, no new build); bytecode not written "
                        "(PYTHONDONTWRITEBYTECODE=1 and -B for the launcher, sys.dont_write_bytecode in the runner) and not "
                        "read for any module imported after start (sys.pycache_prefix set to a directory that is never "
                        "created); credential-free environment from scripts/launch.py; seal checked before start"),
        "commands": ["cd ../../toolkit && python3 -B -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 python3 -B "
                     "../projects/study-091/scripts/launch.py rerun rerun_extension.py",
                     "environment/.venv/bin/python -B validate/compare_rerun.py --write"],
        "command_cwd": "the package directory for the second command; the first ran with the equivalent absolute paths",
        "runner": "scripts/rerun_extension.py calls the sealed scripts/run_extension.py main() unchanged, with its output "
                  "directory, run record path and overwrite check pointed at results/rerun/",
        "first_run": f"{FIRST}/", "rerun_outputs": [f"{RERUN}/bounds.jsonl", f"{RERUN}/summary.json",
                                                     f"{RERUN}/progress.jsonl", "results/rerun/extension-run.json"],
        "receipt": "results/receipts/rerun.json.gz", "receipt_returncode": receipt["returncode"],
        "runner_seconds": receipt["seconds"], "run_record_exit_code": run.get("exit_code"),
        "console_log": "results/logs/rerun-console.log", "started": console[0].removeprefix("started "),
        "finished": next((l.removeprefix("finished ") for l in console if l.startswith("finished ")), None),
        "compared": ["rows[].test_index", "rows[].label", "rows[].target"] + [f"rows[].{k}" for k in VARIANTS]
                    + ["rows[].mechanism_at_fastlin_eps.*[].unstable", "rows[].mechanism_at_fastlin_eps.*[].mean_width",
                       "summary.point.final_pass_share (4 decimals)", "summary.images", "summary.images_used",
                       "summary.decision", "summary.ordering.discordant", "summary.ordering.ada_above",
                       "summary.ordering.inconclusive"] + [f"summary.{n}" for n, _, _ in floats],
        "excluded_fields": ["summary.seconds", "progress.jsonl seconds", "receipt seconds"],
        "tolerances": {"certified_eps": "1e-9 relative per image (PROTOCOL.md, same machine)",
                       "S": "equal to 4 decimals (PROTOCOL.md, same machine)",
                       "other summary floats and mean_width": "1e-9 relative (chosen here, stricter than needed)",
                       "identities, counts, unstable counts, decision": "exact"},
        "rows_compared": min(len(rows1), len(rows2)),
        "max_relative_difference": max_rel,
        "S": {"first": s1, "rerun": s2},
        "matched": not diffs,
        "differences": diffs,
    }
    text = json.dumps(record, indent=1) + "\n"
    if write:
        with open(path("results/rerun.json"), "x") as f:
            f.write(text)
        print(f"wrote results/rerun.json: matched {record['matched']}, {len(diffs)} differences")
    else:
        print(text)
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
