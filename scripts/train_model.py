"""Train the MNIST 3x[1024] ReLU MLP (two hidden layers of 1024) once; refuses to replace an existing model."""
import json
import time

import numpy as np

from common import MODEL, open_new, pkg_path, write_json_once
from src import mlp, mnist

HIDDEN = (1024, 1024)
RECIPE = {"epochs": 10, "batch": 256, "lr": 0.05, "decay": 1e-4, "momentum": 0.9, "seed": 0}


def main():
    started = time.time()
    x, y = mnist.load("train")
    log_path = pkg_path("results/model/train-log.jsonl")
    with open_new(log_path) as log:
        def note(epoch, step):
            log.write(json.dumps({"epoch": epoch + 1, "step": step, "seconds": round(time.time() - started, 1)}) + "\n")
            log.flush()
        weights, biases = mlp.train(x, y, HIDDEN, log=note, **RECIPE)
    with open_new(pkg_path(MODEL), "xb") as f:
        mlp.save(f, weights, biases)
    xt, yt = mnist.load("test")
    w64, b64 = mlp.load(pkg_path(MODEL))
    acc = float((mlp.logits(w64, b64, xt).argmax(axis=1) == yt).mean())
    write_json_once("results/model/train-summary.json", {
        "hidden": list(HIDDEN), "recipe": RECIPE, "train_images": int(len(x)),
        "test_accuracy": acc, "test_images": int(len(xt)), "seconds": round(time.time() - started, 1),
        "numpy": np.__version__})
    print(f"test accuracy {acc:.4f} on {len(xt)} images, {time.time() - started:.1f} s")


if __name__ == "__main__":
    main()
