"""MNIST from the four standard idx files, scaled to [-0.5, 0.5] as in the released setup_mnist.py."""
import gzip
import hashlib
import os

import numpy as np

DEFAULT_DIR = os.environ.get("MNIST_DIR") or os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "cache", "datasets", "mnist"))

SHA256 = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}


def _read(name, directory):
    with open(os.path.join(directory, name), "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != SHA256[name]:
        raise ValueError(f"sha256 mismatch for {name} in {directory}")
    data = gzip.decompress(raw)
    if "images" in name:
        n = int.from_bytes(data[4:8], "big")
        return np.frombuffer(data, dtype=np.uint8, offset=16).reshape(n, 784)
    return np.frombuffer(data, dtype=np.uint8, offset=8)


def load(split, directory=DEFAULT_DIR):
    prefix = "train" if split == "train" else "t10k"
    x = _read(f"{prefix}-images-idx3-ubyte.gz", directory).astype(np.float64) / 255.0 - 0.5
    y = _read(f"{prefix}-labels-idx1-ubyte.gz", directory).astype(np.int64)
    return x, y
