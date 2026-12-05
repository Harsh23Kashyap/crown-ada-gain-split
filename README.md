# Where CROWN-Ada's gain over Fast-Lin comes from

An independent study of "Efficient Neural Network Robustness Certification with General Activation Functions" by Huan Zhang, Tsui-Wei Weng, Pin-Yu Chen, Cho-Jui Hsieh and Luca Daniel (NeurIPS 2018, https://arxiv.org/abs/1811.00866v1). This repository reproduces the paper's comparison of CROWN-Ada with Fast-Lin on a small MNIST network, measures where CROWN-Ada's gain comes from, and includes a static site that shows the result image by image.

## The question

CROWN and Fast-Lin both compute a certified lower bound on the smallest perturbation that can change a ReLU network's prediction. For an unstable ReLU neuron with pre-activation bounds l < 0 < u, Fast-Lin uses the lower slope u/(u-l) and CROWN-Ada picks 0 or 1 by comparing u with |l|. With two or more hidden layers the slopes are used in two places: in the intermediate bounds of the hidden layers, and in the final backward pass that bounds the output margin. The paper credits the gain to the adaptive slope; the sections read for this study do not separate the two places. This study asks how much of CROWN-Ada's certified-radius gain over Fast-Lin is left when the adaptive slopes are used only in the final pass.

## The finding

- With the adaptive slopes in the final pass only, the certified radius keeps a share S = 0.4175 of CROWN-Ada's gain over Fast-Lin, 95% percentile bootstrap interval 0.4113 to 0.4238 (2,000 resamples over images, seed 12345). The denominator is 95 of 95 MNIST test images, 0 excluded, one random target class each, all on one network trained here (3×[1024], two hidden layers, ℓ∞).
- The upper limit is below the 0.75 threshold sealed in PROTOCOL.md before the run, so the registered hypothesis is supported: more than half of the gain needs the tighter intermediate bounds. The interval half-width is 0.006; the design allowed up to 0.10.
- With the adaptive slopes in the intermediate bounds only, the share is S' = 0.5354. The remaining 0.0471 is interaction between the two passes.
- At each image's Fast-Lin certified radius, hidden layer 2 (1,024 units) has 667.8 unstable neurons on average under Fast-Lin intermediate bounds and 583.7 under CROWN-Ada, with mean interval width 1.585 against 1.325.
- In the control, CROWN-Ada's radius is above Fast-Lin's on 95 of 95 images (two-sided sign test p = 5.0e-29). The mean per-image gain is +16.8%, against +16.2% reported in Table 6 for this network size. Ours is a mean of per-image ratios on a retrained model; the paper's is a ratio of mean bounds over 100 images on the authors' model.

## What was reproduced, extended and built

- Reproduced: the ordering and the relative gain of CROWN-Ada over Fast-Lin. The authors' pretrained model archive did not respond on 1 December 2026, so the network was retrained (seed 0, 10 epochs, recipe after the released train_nlayer.py) and reaches 98.03% test accuracy (9,803 of 10,000). On 20 development images kept out of the cohort, CROWN-Ada was above Fast-Lin on 20 of 20 and the improvement of means was +16.8% (preset tolerance +8.1% to +32.4%). Absolute bounds are not comparable with the paper: the mean Fast-Lin bound on those images is 0.008779, 2.5 times below the reported 0.02216.
- Extended: four variants per image (intermediate rule times final-pass rule, each Fast-Lin or CROWN-Ada). The question, cohort, endpoint and thresholds were sealed in PROTOCOL.md before any mixed variant was computed.
- Measured: the certified radius of each variant for 95 images, plus unstable-neuron counts and interval widths at the Fast-Lin radius.
- Built: website/ is a static page. A reader picks any of the 95 cohort images, compares it with a second one, steps through the four variants and exports the chosen cases as JSON. website/tools/check_export.py checks an export against the page data and results/extension/bounds.jsonl.

## Install and run

Python 3.14 and uv, CPU only. Versions and pins are in environment/README.md and FEASIBILITY.md.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

MNIST is not included. Put the four standard idx files in one directory and set MNIST_DIR to it; src/mnist.py checks each file's sha256 against the values in FEASIBILITY.md and stops on a mismatch.

Runs, in order. Each runner refuses to overwrite earlier outputs, so to repeat a run, work in a copy without the matching results/ folder:

```
python3 scripts/launch.py train train_model.py
python3 scripts/launch.py baseline run_baseline.py
python3 scripts/launch.py extension run_extension.py
python3 scripts/launch.py rerun rerun_extension.py
```

scripts/launch.py writes a gzip receipt and imports the receipt helper from the prt toolkit (set PRT_TOOLKIT to it). Without the toolkit, run a runner directly, for example `environment/.venv/bin/python scripts/run_extension.py`; it still checks the seal but writes no receipt.

Checks on the saved outputs:

```
environment/.venv/bin/python -B validate/validate_extension.py
python3 -B validate/compare_rerun.py
python3 -B website/build/check_projection.py
python3 -B website/tools/check_export.py <export.json>
```

The validator needs MNIST_DIR. The other three use only the Python standard library.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run build` writes website/dist/; `npm run preview` serves it on 127.0.0.1. Set SITE_BASE to the path the host serves the site under before building; the default is relative (./).

## Evidence labels

Each claim in CLAIMS.md and claims.json carries one label:

- actual local execution: ran once on this laptop, with a receipt.
- separately implemented local validation: recomputed by validate/validate_extension.py, which imports nothing from src/ or scripts/.
- clean rerun: reproduced bitwise by a second run on the same machine and recomputed by the validator.
- unrun: not run; the command is listed.

No claim is labelled fresh reproduced, because no second machine was used. The site was checked locally (QA 40 of 40 checks in qa/qa-report.json) and has not been deployed.

## Limits

- One trained model. Between-model variance is not estimated, so the interval covers image-to-image variation only; S could move with training length, seed or architecture.
- One network size, one norm (ℓ∞) and random targets only. With one hidden layer the split is trivial, because the whole gain must come from the final pass. Deeper networks were not tested.
- src/crown.py is checked by unit tests (bounds hold against 4,000 sampled points per case on small random networks and equal the exact margin at ε = 0) but not against the released code or auto_LiRPA on the same weights.
- The validator recomputes every summary value from the raw outputs but not the per-image bounds, and the rerun repeats the same code on the same machine. Together they test determinism and bookkeeping, not the correctness of the bound code.
- The radius search doubles from 0.01 and then bisects 20 times. The paper says binary search; the released code uses a fixed-step schedule.

## Licenses and credits

- Our code and outputs: MIT License (LICENSE).
- Data and the trained weights: DATA_AND_LICENSES.md. MNIST is CC BY-SA 3.0 (Yann LeCun and Corinna Cortes), so the files derived from it here are released under the same license.
- Third-party tools and the consulted CROWN code (Apache License 2.0, read, not copied): THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of "Efficient Neural Network Robustness Certification with General Activation Functions"; not affiliated with or endorsed by its authors.
