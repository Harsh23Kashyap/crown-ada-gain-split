"""Clean rerun of the sealed extension into results/rerun/, with bytecode reading and writing off.

Calls the sealed scripts/run_extension.py main() unchanged. Only its output directory, its run record path and
its overwrite check point at results/rerun/; the seal check is kept. results/extension is never touched.
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
# A prefix that is never created: every package module compiles from source, existing __pycache__ is ignored.
sys.pycache_prefix = os.path.join(PKG, "results", "rerun", "no-bytecode")

import run_extension as sealed  # noqa: E402
from common import check_seal, write_json_once  # noqa: E402

OUT_DIR = "results/rerun/extension"
RUN_RECORD = "results/rerun/extension-run.json"


def preflight(pkg=PKG):
    problems = check_seal(pkg)
    for rel in (OUT_DIR, RUN_RECORD):
        if os.path.exists(os.path.join(pkg, rel)):
            problems.append(f"output exists, refusing to overwrite: {rel}")
    return problems


def redirected_write(rel, record):
    return write_json_once(RUN_RECORD if rel == "results/extension-run.json" else rel, record)


if __name__ == "__main__":
    sealed.OUT_DIR = OUT_DIR
    sealed.preflight = preflight
    sealed.write_json_once = redirected_write
    sys.exit(sealed.main())
