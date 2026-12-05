# Environment

Python 3.14 with numpy 2.3.5 and pytest 9.2.0, pinned in `uv.lock`. CPU only; no GPU, no network after setup.

Fresh machine:

```
cd environment
uv sync --frozen          # creates environment/.venv from uv.lock
cd ..
environment/.venv/bin/python -m pytest -q tests
```

MNIST: place the four standard idx files (`train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz`, `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz`) in one directory and set `MNIST_DIR` to it. `src/mnist.py` checks each file's sha256 (listed in FEASIBILITY.md) and stops on a mismatch.

Runs (each writes a gzip receipt under `results/receipts/` and refuses to overwrite earlier outputs):

```
python3 scripts/launch.py train train_model.py        # model, about 15 s
python3 scripts/launch.py baseline run_baseline.py    # development slice, about 25 s
python3 scripts/launch.py extension run_extension.py  # sealed run, checks results/freeze.json first
```

`scripts/launch.py` imports the receipt helper from the professor-research toolkit (`PRT_TOOLKIT`, default `../../toolkit`). The runners fall back to a local copy of the seal check when the toolkit is absent.
