# Substance

## What an expert learns

On one retrained MNIST 3×[1024] ReLU network, using CROWN-Ada's adaptive slopes only in the final backward pass keeps 0.4175 of its certified-radius gain over Fast-Lin (95% interval 0.4113 to 0.4238, 95 images), so more than half of the gain at this depth needs the tighter intermediate bounds, which leave fewer unstable neurons in hidden layer 2 (583.7 against 667.8 of 1,024 on average).

## Strongest objection

The split is measured on a single network trained here (seed 0, 10 epochs), not the authors' model, and its certified bounds are 2.5 times smaller than the paper's on the development images. The share could move with training, depth, norm or target choice, none of which was varied, and the bound code was checked by unit tests against sampled points but not against the released code or auto_LiRPA on the same weights. The interval covers image-to-image variation only.

## Auditor verdict

Accept (auditor, 2 December 2026). All 33 evidence pointers behind the 15 claims resolve to the stated values, and the display values of all 15 claims appear in the built page. The result is one sealed endpoint with a control that matches Table 6 (+16.8% against +16.2%), a separate validator (29 of 29 checks, 6 of 6 planted corruptions rejected) and a same-machine rerun that matched bit for bit. It is narrow, not thin: one retrained network, one norm, one target rule, and no cross-check of the bound code against the released code or auto_LiRPA, all of which FINDINGS.md and the page state. One condition before public deployment: the MNIST license is still unverified while the public release carries weights and per-image labels derived from MNIST (AUDIT.md, Ethics).
