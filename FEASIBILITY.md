# Feasibility

Checked 2026-12-01 on an Apple laptop, 14 CPU cores, macOS (Darwin 25.6.0), CPU only.

## Route

A numpy reimplementation of the CROWN and Fast-Lin ReLU bounds (`src/crown.py`), a numpy MLP trainer (`src/mlp.py`) and MNIST read from the four standard idx files. The released TensorFlow 1.8 or 1.10 code and auto_LiRPA were not installed: the first needs an old TensorFlow under conda, the second pins torch below 1.13, which predates Python 3.14 (wheel availability not checked), and neither is needed for closed-form ReLU bounds. auto_LiRPA was not checked for a Fast-Lin slope option (unrun from the reading stage).

## Tools

| Tool | Version | Source |
|---|---|---|
| Python | 3.14.6 | Homebrew `python@3.14` |
| uv | 0.11.31 | Homebrew |
| numpy | 2.3.5 (Accelerate BLAS) | PyPI wheel, `environment/uv.lock` |
| pytest | 9.2.0 | PyPI wheel, `environment/uv.lock` |

Install commands used:

```
cd environment
export UV_CACHE_DIR=../../../cache/uv   # the shared uv cache
uv lock
uv sync --frozen
```

Lockfile: `environment/uv.lock`, sha256 fb9204dc5abddb50beabaf29e2f309207ff3653a3e1b9fdf17635abbe8ce43b1 (8 packages).

## Pinned inputs

MNIST idx files, read from the shared cache `cache/datasets/mnist/`; the loader refuses a file whose sha256 differs. The md5 of each file equals the checksum listed for it in torchvision's MNIST dataset class (`torchvision/datasets/mnist.py`; mirror https://ossci-datasets.s3.amazonaws.com/mnist/). Original page: http://yann.lecun.com/exdb/mnist/. License: no license statement checked (open question from the reading); the files are not copied into this package.

| File | sha256 | md5 |
|---|---|---|
| train-images-idx3-ubyte.gz | 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609 | f68b3c2dcbeaaa9fbdd348bbdeb94873 |
| train-labels-idx1-ubyte.gz | 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c | d53e105ee54ea40749a09fcbcd1e9432 |
| t10k-images-idx3-ubyte.gz | 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6 | 9fb629c4189551a2d022fa330f9573f3 |
| t10k-labels-idx1-ubyte.gz | f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6 | ec29112dd5afa0611ce80d1b7f02629c |

Trained model: `results/model/mnist_3x1024.npz`, sha256 09fbc558f56956e36c9607b61af75fd6f7359bc3f41a6cc19022971e03541211, 7.4 MB, numpy arrays only (loaded with `allow_pickle=False`).

Code read for the recipe: https://github.com/huanzhang12/CROWN-Robustness-Certification at commit c195bed8ce553b873cc3aedc6046238be9867c28 (Apache-2.0), `train_nlayer.py` (lines 50 to 80 in full, other lines through grep), `setup_mnist.py` line 29. No code was copied.

## Preflight

| Check | Result | Evidence label |
|---|---|---|
| Unit tests (`pytest tests`) | 16 of 16 pass: soundness against 4,000 sampled points per case for 4 rule pairs and 2 norms, exact at ε = 0, no intermediate part with one hidden layer, slope rules, bisection tightness, target rule, runner refusal, share, decision and sign-test rules | actual local execution |
| Training, 10 epochs | 15.1 s; test accuracy 98.03% (9,803 of 10,000) | actual local execution |
| Baseline, 20 images × 2 methods | 23.4 s in total; 0.57 s per certified ε | actual local execution |
| Extension, 95 images × 4 variants plus the mechanism check | about 4 minutes, from 0.57 s per certified ε | proposed, estimate |

Disk: package working data about 8 MB. Free disk at the check: 25 GB.
