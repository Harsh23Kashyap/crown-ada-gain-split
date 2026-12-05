"""Run one stage script under a gzip receipt with a credential-free environment.

Usage: python3 scripts/launch.py <receipt-name> <script.py> [args...]
"""
import os
import sys

from common import PKG, pkg_path

from prt.integrity import run_with_receipt

PYTHON = os.path.join(PKG, "environment", ".venv", "bin", "python")


def main():
    name, script, *args = sys.argv[1:]
    env = {"PATH": "/usr/bin:/bin", "HOME": PKG, "LANG": "C.UTF-8", "PYTHONHASHSEED": "0"}
    rec = run_with_receipt([PYTHON, os.path.join("scripts", script), *args],
                           pkg_path(f"results/receipts/{name}.json.gz"), cwd=PKG, timeout=5400, env=env)
    sys.stdout.write(rec["stdout"][-4000:])
    sys.stderr.write(rec["stderr"][-4000:])
    print(f"receipt results/receipts/{name}.json.gz: returncode {rec['returncode']}, {rec['seconds']} s")
    return 124 if rec["returncode"] is None else rec["returncode"]


if __name__ == "__main__":
    sys.exit(main())
