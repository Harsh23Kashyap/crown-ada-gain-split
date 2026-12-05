# Protocol: where does CROWN-Ada's gain over Fast-Lin come from?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal`, which hashes this file, the code, the tests, the lockfile and the trained model into `results/freeze.json`. The baseline and the discriminating-power check ran on the development slice before the seal (BASELINE_FIDELITY.md, `results/exposure-ledger.md`). No mixed variant has been computed on any image. A first seal made a few minutes earlier, before any extension computation, is kept as `results/freeze-superseded-1.json`; it was replaced only to remove local filesystem paths from this file and `src/mnist.py` that the privacy scan flags. No design value changed.

## Question

On a ReLU MLP with two hidden layers, how much of CROWN-Ada's certified-bound gain over Fast-Lin survives when the adaptive slopes are used only in the final backward pass, with Fast-Lin intermediate bounds?

## Hypothesis

H1: a material share of the gain needs the tighter intermediate pre-activation bounds, so S < 0.75 (S defined under Primary endpoint). Mechanism: CROWN-Ada slopes in hidden layer 1 narrow the interval of hidden layer 2, leaving fewer unstable neurons at the same ε, and the effect compounds with depth. The alternative: the final pass carries most of the gain (S > 0.75).

## Data

MNIST test set, 10,000 images, scaled to [-0.5, 0.5]; files pinned by sha256 in FEASIBILITY.md. Model: `results/model/mnist_3x1024.npz` (two hidden layers of 1024 ReLU units, trained here with seed 0, test accuracy 98.03%), sealed.

## Evaluation cohort

Rule fixed in `src/cohort.py`: permute the 10,000 test indices with numpy seed 2018, keep correctly classified images in that order. Positions 1 to 20 are the development slice, already used. The evaluation cohort is positions 21 to 115: 95 images, disjoint from the development slice. One target per image, drawn from the 9 other classes with numpy seed equal to the test index. Cohort size: the smallest that clears the precision floor in the Analysis plan (95, from `results/baseline/power-check.json`).

## Methods

Certified ℓ∞ radius ε per image by doubling from 0.01 to bracket and 20 bisection steps (`src/crown.py`), for four variants named intermediate rule/final rule:

- fastlin/fastlin: Fast-Lin (lower slope u/(u-l) everywhere).
- ada/ada: CROWN-Ada (lower slope 1 if u ≥ |l|, else 0, everywhere).
- fastlin/ada: hidden-layer bounds from Fast-Lin slopes; CROWN-Ada slopes in the final margin pass.
- ada/fastlin: the reverse.

The bound is on logit[label] minus logit[target] directly. Runner: `scripts/run_extension.py` through `scripts/launch.py`, which keeps a gzip receipt.

## Control

Fast-Lin and CROWN-Ada on the same model, images, targets and search; the mixed variants differ from them only in which pass uses which lower slope. The strongest comparator, optimized slopes as in later work, is outside this protocol.

## Primary endpoint

S = mean(B_fa - B_ff) / mean(B_aa - B_ff) over the cohort, where B is the certified ε of the named variant. Numerical target: H1 is supported if the 95% interval for S lies entirely below 0.75.

## Analysis plan

- Independent unit: the test image. One target per image, so no clustering within the cohort. All images share one trained model, so the result is conditional on that model; between-model variance is not estimated.
- Interval: percentile bootstrap over images, 2,000 resamples, numpy seed 12345.
- Decisions: supported if the upper 95% limit is below 0.75; not supported if the lower limit is above 0.75; tie with a final-pass-only account if the interval lies inside 0.85 to 1.15 (equivalence margin, checked first); otherwise inconclusive.
- Minimum detectable effect and sample size: on the 20 development images the full gain has mean 0.001475 and coefficient of variation 0.248. Assuming the variant gain varies no more than the full gain and S ≤ 1, the interval half-width is at most 1.96 × 2 × 0.248 / √n; a half-width of 0.10 needs n = 95. The design therefore resolves S when it is more than 0.10 from 0.75.
- Ordering check: CROWN-Ada above Fast-Lin on the cohort mean, with a two-sided sign test over images. Discordant-pair floor: at least 10 images where the two bounds differ by more than 1e-6 relative; below that the ordering check is inconclusive. The development slice had 20 of 20 above (sign test p = 1.9e-6).
- Exclusions: an image whose bound is not finite and positive in all four variants is excluded and counted. More than 5 of 95 excluded makes the result inconclusive.

## Secondary measures

- Mechanism check: at each image's Fast-Lin certified ε, the mean count of unstable neurons in hidden layer 2 and its mean interval width, under Fast-Lin against CROWN-Ada intermediate bounds. H1 predicts fewer unstable neurons and narrower intervals under CROWN-Ada. If S < 0.75 without that drop, the split stands and the mechanism is not supported.
- Intermediate-only share S' = mean(B_af - B_ff) / mean(B_aa - B_ff), and the interaction 1 - S - S'.
- Mean relative gain of CROWN-Ada over Fast-Lin on the cohort, against +16.2% reported (Table 6).

## Costs

About 4 minutes on one laptop CPU (95 images × 4 variants at about 0.57 s per certified ε, plus the mechanism check). No paid tools, no network.

## Rerun tolerance

The run is deterministic (fixed seeds, float64 bounds). A clean rerun on the same machine must reproduce every certified ε to a relative difference of 1e-9 and S to 4 decimals. On another machine or BLAS build: 1e-6 relative per image and S within 0.001.

## Failure handling

The runner refuses to start if the seal check fails or any output exists. A crash keeps the partial `results/extension/bounds.jsonl`, the progress log and the receipt. A fix is written as `AMENDMENT-1.md` with a new output directory; the cohort, endpoint and thresholds do not change after the seal.

## Validation scope

Validated by unit tests: the bounds hold against 4,000 sampled points per case on small random networks (4 rule pairs, ℓ∞ and ℓ2), equal the exact margin at ε = 0, show no intermediate part with one hidden layer, and the bisection returns a certified ε within 1% of the failing one. Not validated: agreement with the released code or auto_LiRPA on the same weights, other models or seeds, other norms and targets.

## Unrun

- The extension itself, from this package directory: `cd ../../toolkit && python3 -m prt heavy -- python3 ../projects/study-091/scripts/launch.py extension run_extension.py`
- ℓ1 and ℓ2 norms, runner-up and least-likely targets, and 2×[1024] and 4×[1024] models.
- Cross-check against the released code or auto_LiRPA on the same weights.
- LP-Full and the Figure 2 claim; timing claims.
