# Paper selection: Cho-Jui Hsieh (UCLA)

Checked 2026-12-01. Rule for this package: shortlist at most 2 papers and take the first that passes the feasibility gate (pip or npm code, public data, primary experiment plus its clean rerun under 30 minutes on a CPU-only Apple laptop, free tools).

## Candidate 1: Efficient Neural Network Robustness Certification with General Activation Functions (CROWN)

- Venue and year: NeurIPS 2018 (arXiv comment: "Accepted by NIPS 2018").
- Authors, from the author block of the arXiv 1811.00866v1 LaTeX source: Huan Zhang (University of California, Los Angeles, and IBM Research), Tsui-Wei Weng (MIT), Pin-Yu Chen (IBM Research), Cho-Jui Hsieh (University of California, Los Angeles), Luca Daniel (MIT). Hsieh is author 4 of 5; Zhang and Weng are marked as equal contributors.
- Open access: https://arxiv.org/abs/1811.00866v1 (PDF and LaTeX source bundle).
- Code: https://github.com/huanzhang12/CROWN-Robustness-Certification, commit c195bed8ce553b873cc3aedc6046238be9867c28 (shallow clone, 2026-12-01). The README says the repository moved to https://github.com/IBM/CROWN-Robustness-Certification and both are kept in sync. LICENSE file read: Apache License 2.0, copyright 2018 IBM Corp., Huan Zhang and Tsui-Wei Weng.
- Second implementation from an overlapping author group: auto_LiRPA, https://github.com/Verified-Intelligence/auto_LiRPA. LICENSE file read: BSD 3-Clause. PyPI auto_LiRPA 0.3 (uploaded 2022-09-21) requires torch >=1.8.0,<1.13.0.
- Data: MLPs on MNIST and CIFAR-10. The paper evaluates pretrained ReLU models released with Fast-Lin; the README's model archive (http://jaina.cs.ucdavis.edu/datasets/adv/relu_verification/models_crown.tar) returned no response headers within 10 seconds on 2026-12-01. MNIST is public; it ships without a license file and I found no license statement in this stage.
- Feasibility gate:
  - Authorship: pass (author block above).
  - Access: pass (arXiv v1 PDF and source).
  - Artifact: partial pass. The released code needs TensorFlow 1.8 or 1.10 with numba under conda (README); I did not try to install it here, and the pretrained models are unreachable. The bounds are closed form (Theorem 3.2 and Corollary 3.3) and the adaptive ReLU rule is one line (Section 3.2), so the comparison can run with auto_LiRPA from pip or a short numpy reimplementation, on MLPs retrained locally. Retrained models mean the absolute bounds will not match Table 4; the effect under test is the ratio of CROWN-Ada to Fast-Lin bounds on the same model.
  - Data: pass (MNIST through the torchvision downloader).
  - Compute fit: pass, estimated, not run. Table 6 reports per-image certification times on one 2.0 GHz Skylake core of 1.15 to 1.37 s for CROWN-Ada and 0.69 to 0.81 s for Fast-Lin on MNIST 3×[1024]. For 100 test images, one norm and both methods that is about 3.5 minutes, plus training the MLP on CPU (not measured, a few minutes expected). Estimate: about 10 minutes per run, about 20 minutes with the clean rerun.
  - Scale: pass. Table 6 shows the effect at small width: CROWN-Ada beats Fast-Lin by 7.6% to 9.5% on MNIST 2×[1024] and by 14.6% to 16.6% on MNIST 3×[1024], in 9 of 9 norm and target settings for each network. The primary quantity is a certified bound, not a wall-clock time.
- Substance scores: scientific value 24/30, centrality 22/25, headroom 14/20, scale invariance 12/15, application and fit 9/10; total 81/100.
  - Scientific value: linear bound propagation with an adaptive ReLU relaxation for general activations; later verifiers from overlapping authors (auto_LiRPA, α,β-CROWN) build on it.
  - Centrality: Hsieh is a co-author, and his homepage lists a tutorial on neural network verification.
  - Headroom: in Figure 2, by visual reading of the bars, LP-Full sits at or above CROWN-Ada in 4 of 4 small-network panels, while the text says CROWN-Quad and CROWN-Ada "achieve the largest lower bounds". Certified bounds also sit far below attack upper bounds (0.02576 against 0.1484 for MNIST 3×[1024], ℓ∞, random target, Table 6).
  - Scale invariance: the gap over Fast-Lin is present at 2×[1024] and grows with depth in Table 6.
  - Application and fit: certification of small models on a public benchmark, CPU only, in the robustness and optimization area.

## Candidate 2: Towards Fast Computation of Certified Robustness for ReLU Networks (Fast-Lin)

- arXiv 1804.09699; venue not checked in this stage.
- Authors (arXiv API): Tsui-Wei Weng, Huan Zhang, Hongge Chen, Zhao Song, Cho-Jui Hsieh, Duane Boning, Inderjit S. Dhillon, Luca Daniel. Hsieh is author 5 of 8. Affiliations not checked.
- Code: https://github.com/huanzhang12/CertifiedReLURobustness. LICENSE file read: BSD 2-Clause, copyright 2018 Lily Weng, Huan Zhang and Hongge Chen.
- Feasibility gate: not run, because candidate 1 passed first. Candidate 1 also contains Fast-Lin as its baseline; the CROWN paper states that Fast-Lin is a special case of CROWN.
- Substance scores: not scored.

## Chosen paper

Chosen paper: Efficient Neural Network Robustness Certification with General Activation Functions (Zhang, Weng, Chen, Hsieh, Daniel; NeurIPS 2018; arXiv 1811.00866v1).

Why it won: it is the first candidate to pass the gate, it sits in the professor's robustness line of work, and its main comparison (CROWN-Ada against Fast-Lin certified lower bounds on MNIST ReLU MLPs, 100 test images, random targets; Tables 4 and 6) shows the effect at a width this laptop can train and certify in minutes. Planned scale: MNIST 2×[1024] or 3×[1024], models retrained locally, one norm first.
