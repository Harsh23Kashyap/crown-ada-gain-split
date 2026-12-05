# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. The machine-readable copy is claims.json; the two must stay identical.

| Id | Claim | Label | Evidence |
|---|---|---|---|
| C1 | With CROWN-Ada's adaptive slopes used only in the final backward pass and Fast-Lin bounds for the hidden layers, the certified radius keeps 0.4175 of CROWN-Ada's gain over Fast-Lin (95% interval 0.4113 to 0.4238, 95 of 95 MNIST test images, one retrained 3×[1024] ReLU network, ℓ∞, random targets). | clean rerun | results/extension/summary.json (point, final_pass_share_ci95, images_used); results/extension-validation.json (recomputed); results/rerun.json (S) |
| C2 | The upper limit, 0.4238, is below the 0.75 threshold sealed before the run, so the registered hypothesis is supported: more than half of the gain needs the tighter intermediate bounds. | clean rerun | results/extension/summary.json (decision); PROTOCOL.md (Primary endpoint); results/freeze.json |
| C3 | The 95% interval half-width is 0.006; the registered design allowed up to 0.10. | clean rerun | results/extension/summary.json (final_pass_share_ci95); results/baseline/power-check.json (half_width_target) |
| C4 | Using the adaptive slopes only for the intermediate bounds keeps 0.5354 of the gain. | clean rerun | results/extension/summary.json (intermediate_share); results/rerun.json |
| C5 | The remaining 0.0471 of the gain is interaction between the two passes. | separately implemented local validation | results/extension-validation.json (recomputed interaction) |
| C6 | At each image's Fast-Lin certified radius, hidden layer 2 (1,024 units) has 667.8 unstable neurons on average under Fast-Lin intermediate bounds and 583.7 under CROWN-Ada, with mean interval width 1.585 against 1.325. | clean rerun | results/extension/summary.json (mechanism); results/rerun.json |
| C7 | Hidden layer 1 bounds are identical under both rules in 95 of 95 images, because they use no relaxation. | separately implemented local validation | results/extension-validation.json (checks) |
| C8 | CROWN-Ada's certified radius is above Fast-Lin's on 95 of 95 images (two-sided sign test p = 5.0e-29). | clean rerun | results/extension/summary.json (ordering); results/extension-validation.json (recomputed ordering) |
| C9 | The mean per-image gain is +16.8%, against +16.2% reported in Table 6 for this network size; ours is a mean of per-image ratios on a retrained model, the paper's a ratio of mean bounds over 100 images on the authors' model. | clean rerun | results/extension/summary.json (mean_relative_gain); BASELINE_FIDELITY.md (Reported) |
| C10 | The network was retrained here (seed 0, 10 epochs) and reaches 98.03% test accuracy (9,803 of 10,000), because the authors' pretrained model archive did not respond on 1 December 2026. | actual local execution | results/model/train-summary.json; results/receipts/train.json.gz; BASELINE_FIDELITY.md (Reported) |
| C11 | Absolute bounds are not comparable with the paper: on 20 development images the mean Fast-Lin bound is 0.008779, 2.5 times below the reported 0.02216. | actual local execution | results/baseline/summary.json; BASELINE_FIDELITY.md (Verdict) |
| C12 | A separately written validator recomputed every summary value from the raw outputs (29 of 29 checks pass) and rejected 6 of 6 planted corruptions. | separately implemented local validation | results/extension-validation.json (passed, corruption_tests) |
| C13 | A clean rerun on the same machine reproduced all 380 certified radii (95 images, 4 variants) and every compared summary value bitwise. | clean rerun | results/rerun.json (matched, max_relative_difference) |
| C14 | The sealed run took 263.1 s of runner time on one laptop CPU. | actual local execution | results/extension-run.json (runner_seconds); results/receipts/extension.json.gz |
| C15 | Not run: ℓ1 and ℓ2 norms, runner-up and least-likely targets, the 2×[1024] and 4×[1024] networks, and a cross-check of the bound code against the released code or auto_LiRPA on the same weights. | unrun | PROTOCOL.md (Unrun); FINDINGS.md (Unrun) |

Labels: "clean rerun" means the first run was reproduced bitwise by a second run on the same machine and the values were recomputed by the separate validator. No claim is labelled fresh reproduced, since no second machine was used.
