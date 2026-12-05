# Baseline fidelity: CROWN-Ada against Fast-Lin on MNIST 3×[1024]

Reported, Ours and Tolerance were written on 2026-12-01 before the model was trained and before any bound was computed. Verdict was added after the run.

## Reported

- Source: arXiv 1811.00866v1, Appendix E.1, Table 6, row MNIST 3×[1024], ℓ∞ norm, random target. Average certified lower bound over 100 random test images: Fast-Lin 0.02216, CROWN-Ada 0.02576, improvement +16.2%. Attack upper bound (CW/EAD) 0.1484.
- Same table, same network: the improvement is +14.6% to +16.6% across all 9 norm and target settings. For MNIST 2×[1024] it is +7.6% to +9.5%, so the reported ordering is CROWN-Ada above Fast-Lin, with a larger gap at the deeper network.
- The authors released code (Apache-2.0) but not bound outputs or logs; the pretrained model archive named in the README gave no response on 2026-12-01. There is no released output to replay, so this baseline is the smallest run that can show the reported ordering.

## Ours

- Implementation: a numpy reimplementation of the linear bounds of Theorem 3.2 and Corollary 3.3 for ReLU (`src/crown.py`). Fast-Lin is the lower slope u/(u-l) for unstable neurons, CROWN-Ada is slope 1 when u ≥ |l| and 0 otherwise (Section 3.2). Both use the chord as the upper bound. The released TensorFlow 1.x code was not run.
- Model: retrained here, not the authors' model. 3×[1024] means three linear layers (two hidden layers of 1024), the convention printed by `train_nlayer.py` in the released code ("Training a len(params)+1 layer model"). Recipe after the released `train_nlayer.py` (he_uniform initialisation, Nesterov SGD with momentum 0.9, batch 256, Keras-style rate decay), shortened to 10 epochs at rate 0.05 and decay 1e-4 for time; the paper does not give the recipe of its ReLU models. Data scaled to [-0.5, 0.5] as in the released `setup_mnist.py`.
- Margin: the bound is computed directly on logit[label] minus logit[target] (one specification row through the backward pass), for both methods.
- Search: certified ε by doubling from 0.01 to bracket, then 20 bisection steps. The paper says binary search; the released `compute_worst_bound_multi` uses a fixed-step schedule (open question from the reading, not resolved).
- Images: development slice only, 20 images: the first 20 correctly classified test images in a permutation of the 10,000 test images with numpy seed 2018. Target per image: one of the 9 other classes, drawn with numpy seed equal to the test index. The paper uses 100 images and the Fast-Lin code's draw.
- Norm: ℓ∞ only. ℓ1, ℓ2 and the runner-up and least-likely targets are unrun.

## Tolerance

Stated before running. The baseline is within tolerance when all three hold:

1. Ordering: the mean CROWN-Ada bound is above the mean Fast-Lin bound, and CROWN-Ada is at or above Fast-Lin on at least 18 of the 20 images.
2. Size of the gap: the improvement of means is between +8.1% and +32.4% (half to double the reported +16.2%), because the model is retrained.
3. Model sanity: test accuracy of at least 97% on the 10,000 test images.

Absolute bounds are informational only: a retrained model need not match 0.02216 and 0.02576. They are reported against a factor-of-two band (Fast-Lin mean between 0.011 and 0.044) without entering the verdict.

## Verdict

Filled 2026-12-01 after the run. Evidence label: actual local execution, development slice only. Logs: `results/model/train-summary.json`, `results/baseline/dev-bounds.jsonl`, `results/baseline/summary.json`; receipts `results/receipts/train.json.gz` (returncode 0, 15.4 s) and `results/receipts/baseline.json.gz` (returncode 0, 23.4 s).

| Check | Tolerance | Ours | Pass |
|---|---|---|---|
| Ordering, mean | CROWN-Ada mean above Fast-Lin mean | 0.010255 against 0.008779 | yes |
| Ordering, per image | at least 18 of 20 | 20 of 20 above, 0 of 20 below | yes |
| Improvement of means | +8.1% to +32.4% (reported +16.2%) | +16.8% | yes |
| Test accuracy | at least 97% | 98.03% (9,803 of 10,000) | yes |
| Absolute Fast-Lin mean (informational) | 0.011 to 0.044 | 0.008779 | no, 2.5 times below the reported 0.02216 |

Per-image ratio of CROWN-Ada to Fast-Lin: 1.131 to 1.193 over 20 of 20 images, median 1.165.

Verdict: within tolerance on all three verdict checks. The retrained model has certified bounds about 2.5 times smaller than the paper's model, so absolute numbers are not comparable; the ordering and the relative gap match Table 6 on 20 images. This is a fidelity check of the ordering on one retrained model, not a reproduction of Table 6 values.
