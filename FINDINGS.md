# Findings: where CROWN-Ada's gain over Fast-Lin comes from on one retrained MNIST network

Paper: Zhang, Weng, Chen, Hsieh and Daniel, "Efficient Neural Network Robustness Certification with General Activation Functions", NeurIPS 2018, arXiv 1811.00866v1. Question, hypothesis, cohort, endpoint and thresholds were sealed in PROTOCOL.md before any mixed variant was computed.

## Primary result

When CROWN-Ada's adaptive lower slopes are used only in the final backward pass, with Fast-Lin bounds for the hidden layers, the certified ℓ∞ radius keeps a share S = 0.4175 of CROWN-Ada's full gain over Fast-Lin. The 95% percentile bootstrap interval is 0.4113 to 0.4238 (2,000 resamples over images, seed 12345). The denominator is 95 of 95 cohort images, 0 excluded, each with one randomly drawn target class, all on one network.

The upper limit, 0.4238, is below the 0.75 threshold registered before the run, so the registered decision is "supported": more than half of the gain needs the tighter intermediate bounds. The interval half-width is 0.006; the design allowed up to 0.10, so the result clears the precision floor.

Secondary measures, also registered:

- Using the adaptive slopes only for the intermediate bounds keeps a share S' = 0.5354 of the gain. The remainder, 1 - S - S' = 0.0471, is the interaction between the two passes.
- Mechanism check at each image's Fast-Lin certified radius, hidden layer 2 (1,024 units): mean unstable neurons 667.8 under Fast-Lin intermediate bounds against 583.7 under CROWN-Ada; mean interval width 1.585 against 1.325. Both drop, which is what the hypothesis predicts. Hidden layer 1 is identical under both rules in 95 of 95 images, as it must be, because its bounds use no relaxation.

Evidence: results/extension/summary.json and results/extension/bounds.jsonl (actual local execution, 263.1 s runner time); results/extension-validation.json (separately implemented local validation: 29 of 29 checks pass, 6 of 6 planted corruptions rejected); results/rerun.json (clean rerun on the same machine: all 380 certified radii, 95 images times 4 variants, and every compared summary field bitwise identical).

## Control

Fast-Lin and CROWN-Ada on the same model, images, targets and radius search. CROWN-Ada is above Fast-Lin on 95 of 95 images (95 discordant pairs against a floor of 10; two-sided sign test p = 5.0e-29). The mean per-image relative gain is +16.8%, against +16.2% reported in Table 6 for MNIST 3×[1024], ℓ∞, random targets. The two figures are defined differently: ours is the mean of per-image ratios on our retrained model, the paper's is the ratio of mean bounds over 100 images on the authors' model.

On the 20 development images, used before the seal and kept out of the cohort, the baseline met all three preset fidelity checks: CROWN-Ada above Fast-Lin on 20 of 20, improvement of means +16.8% (tolerance +8.1% to +32.4%), test accuracy 98.03% (9,803 of 10,000).

## What failed

- The authors' pretrained model archive did not respond on 1 December 2026, so the network was retrained here (seed 0, 10 epochs, recipe after the released train_nlayer.py, which the paper does not give).
- Absolute bounds fall outside the informational band set in BASELINE_FIDELITY.md: the mean Fast-Lin bound on the 20 development images is 0.008779, 2.5 times below the reported 0.02216. Absolute values are not comparable with the paper; only the ordering and the relative gap are.
- The released TensorFlow 1.x code was not run, so the bounds come from a numpy reimplementation (src/crown.py) of Theorem 3.2 and Corollary 3.3 for ReLU.

No run failed. The sealed extension and the clean rerun both exited 0, and no amendment was needed.

## Limits

- One trained model. Between-model variance is not estimated, so the interval covers image-to-image variation only; S could move with training length, seed or architecture.
- One network size (3×[1024], two hidden layers), one norm (ℓ∞) and random targets only. With one hidden layer the split is trivial, since the whole gain must come from the final pass; deeper networks were not tested.
- src/crown.py is checked by unit tests (bounds hold against 4,000 sampled points per case on small random networks, equal the exact margin at ε = 0) but not against the released code or auto_LiRPA on the same weights.
- The validator recomputes every summary value from the raw outputs but not the per-image bounds, and the rerun repeats the same code on the same machine. Together they test determinism and bookkeeping, not the correctness of the bound code. The label is clean rerun, not fresh reproduced.
- The radius search doubles from 0.01 and then bisects 20 times. The paper says binary search; the released code uses a fixed-step schedule.
- The comparison is between Fast-Lin and CROWN-Ada only. Optimized slopes, as in later verifiers, are outside this protocol.

## Unrun

- ℓ1 and ℓ2 norms, runner-up and least-likely targets, and the 2×[1024] and 4×[1024] networks: not scripted.
- Cross-check of the bound code against auto_LiRPA on the same weights: `git clone --depth 1 https://github.com/Verified-Intelligence/auto_LiRPA ../../cache/repos/auto_LiRPA`, then a torch environment, which has no pin yet.
- Unit tests in clean mode: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`
- Rerun on another machine or BLAS build (tolerance 1e-6 relative per image, S within 0.001): no second machine.
- LP-Full, the Figure 2 "largest lower bounds" statement and the Table 4 timing claims: not implemented or measured.
- MNIST license statement: not checked; read http://yann.lecun.com/exdb/mnist/ before any public data claim.
