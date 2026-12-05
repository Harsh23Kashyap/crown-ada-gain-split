"""Paths, write-once outputs and the seal check shared by the runners."""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.environ.get("PRT_TOOLKIT", os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, PKG)
if os.path.isdir(TOOLKIT):
    sys.path.insert(1, TOOLKIT)

MODEL = "results/model/mnist_3x1024.npz"

try:
    from prt.integrity import append_progress, check_seal, open_new
except ImportError:
    # Moved copies without the toolkit: the same checks, reimplemented.
    def _sha256(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        return h.hexdigest()

    def check_seal(package_dir, seal_path="results/freeze.json"):
        with open(os.path.join(package_dir, seal_path)) as f:
            record = json.load(f)
        changed = []
        for rel, digest in record["files"].items():
            path = os.path.join(package_dir, rel)
            if not os.path.exists(path):
                changed.append(f"missing: {rel}")
            elif _sha256(path) != digest:
                changed.append(f"changed: {rel}")
        return changed

    def open_new(path, mode="x"):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        return open(path, mode)

    def append_progress(path, record):
        with open(path, "a") as f:
            f.write(json.dumps(record) + "\n")


def pkg_path(rel):
    return os.path.join(PKG, rel)


def write_json_once(rel, record):
    with open_new(pkg_path(rel)) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
