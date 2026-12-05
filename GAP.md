# Gap: CROWN (arXiv 1811.00866v1)

## Demonstrated

- CROWN bounds each neuron's activation between two linear functions and propagates them backward to the input, giving a closed-form certified lower bound on the adversarial distortion in an ℓp ball (Theorem 3.2, Corollary 3.3). For ReLU, CROWN-Ada picks the lower slope 0 or 1 by comparing u with |l|; Fast-Lin is the special case with lower slope u/(u-l).
- Data and models: pretrained, naturally trained ReLU MLPs on MNIST and CIFAR-10; 100 random test images, misclassified ones skipped; runner-up, random and least-likely targets; ℓ1, ℓ2 and ℓ∞.
- Result (Table 6): CROWN-Ada's bound exceeds Fast-Lin's in every reported setting, by +7.6% to +9.5% on MNIST 2×[1024], +14.6% to +16.6% on 3×[1024] and +18.2% to +21.9% on 4×[1024] (9 settings each), and by up to +28.4% on CIFAR-10 6×[2048].
- Assumptions: the ℓp ball is not clipped to the pixel range; the bound is certified for one target class at a time; ε is found by search.

## Reproducible here

- Reproduced on a development slice (BASELINE_FIDELITY.md): a retrained MNIST 3×[1024] model, ℓ∞, random targets, 20 images. CROWN-Ada is above Fast-Lin on 20 of 20 images and the improvement of means is +16.8%, against +16.2% reported. Absolute bounds are 2.5 times smaller than the paper's, because the model is not the authors' model.
- Not reproducible here: the authors' models (archive unreachable on 2026-12-01), the TensorFlow 1.x code (not installed), LP-Full and Reluplex (not implemented), and the timing claims (not measured).

## Weakness

- The paper attributes the gain to the area-minimizing lower slope, but it never separates where the gain arises. With one hidden layer the intermediate bounds are exact intervals, so the whole gain comes from the final backward pass. From two hidden layers on, the adaptive slopes also tighten the intermediate pre-activation bounds, which changes which neurons are unstable and which slopes later layers get. The gain grows with depth in Table 6 (ℓ∞, random target: +8.8% at 2×[1024] and +16.2% at 3×[1024]; +18.2% to +21.9% over the 9 settings at 4×[1024]), and the paper offers no ablation that tells these two sources apart.
- Noted, not pursued: Figure 2 shows LP-Full at or above CROWN-Ada in 4 of 4 small-network panels (visual read), against the text's "largest lower bounds"; the "less than 2X" compute claim fails in 2 of 6 Table 4 rows (ratios 2.13 and 2.33); the text says binary search while the released code uses a fixed-step schedule; the ReLU models' training recipe is not given.

## Prior work

- No literature search at quick depth. Inside the paper, Fast-Lin (arXiv 1804.09699) is the full-method baseline, and the comparison is between full methods only; the CROWN sections read here report no intermediate-versus-final split. The Fast-Lin paper itself was not read.
- Later verifiers from overlapping authors (auto_LiRPA, α,β-CROWN) optimize the slopes. I did not read them, so whether they report this decomposition is not checked.

## Outcomes

- Useful: the share of CROWN-Ada's gain that survives when the adaptive slopes are used only in the final pass is resolved away from 0.75 with a 95% interval half-width of at most 0.10, in either direction.
- Tie: the interval lies inside 0.85 to 1.15, meaning the final pass carries the whole gain within that margin.
- Failure: the interval contains 0.75 (inconclusive), CROWN-Ada is not above Fast-Lin on the cohort mean, or the run does not finish.
