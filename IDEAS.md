# Ideas

## Candidates

1. Gain decomposition (chosen). A 2×2 design on one model: intermediate bounds from Fast-Lin or CROWN-Ada slopes, crossed with the final backward pass using Fast-Lin or CROWN-Ada slopes. It isolates how much of the gain needs tighter intermediate bounds. Cost: the existing bound code with two flags, about 4 minutes for 95 images.
2. Threshold sweep for the adaptive rule. CROWN-Ada sets the lower slope to 1 when u ≥ |l|, which minimizes the area between the bound and ReLU; a rule u ≥ τ|l| with τ in a small grid tests whether τ = 1 is also the best choice for the certified bound. Cheap, but the result is a tuning curve on one model.
3. LP-Full against CROWN-Ada on 2×[20] and 3×[20] networks, to check the "largest lower bounds" sentence against Figure 2. Needs a per-neuron LP solver and an ε search over LPs; too slow to build in this stage.
4. Search sensitivity: the bound from bisection against the released fixed-step ε schedule, to see whether the reported gain depends on the search. Low scientific value.
5. Depth trend on retrained 2×, 3× and 4×[1024] models, to check that the gain grows with depth on models trained here. A replication rather than a new question.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: Fast-Lin, Weng, Zhang, Chen, Song, Hsieh, Boning, Dhillon and Daniel, "Towards Fast Computation of Certified Robustness for ReLU Networks", arXiv 1804.09699, which is the baseline here; the CROWN paper compares the two full methods and reports no split by pass. SELECTION.md names auto_LiRPA and α,β-CROWN as later work from overlapping authors; not read, so any overlap with candidate 1 is unknown.

## Chosen hypothesis

H1: on a retrained MNIST 3×[1024] ReLU MLP, ℓ∞ norm, random targets, a material share of CROWN-Ada's certified-bound gain over Fast-Lin comes from tighter intermediate pre-activation bounds and not from the final backward pass alone.

- Endpoint: S = mean(B_fa - B_ff) / mean(B_aa - B_ff), where B_xy is the certified ε with rule x for the intermediate bounds and rule y for the final pass (f = Fast-Lin, a = CROWN-Ada). H1 predicts S < 0.75.
- Mechanism: CROWN-Ada slopes in hidden layer 1 tighten the pre-activation interval of hidden layer 2, which leaves fewer unstable neurons and narrower intervals at the same ε. This compounding is absent with one hidden layer, and it would explain why the gain grows with depth.
- Mechanism check: at each image's Fast-Lin certified ε, the mean count of unstable neurons in hidden layer 2 and the mean width u - l under CROWN-Ada against Fast-Lin intermediate bounds. H1 predicts fewer unstable neurons and narrower intervals under CROWN-Ada.
- Outcomes that can be told apart: supported (95% interval for S entirely below 0.75); not supported (entirely above 0.75); tie with a final-pass-only account (inside 0.85 to 1.15); inconclusive (contains 0.75). If S is below 0.75 but the mechanism check shows no drop in unstable neurons, the split stands and the stated mechanism is not supported.
