# Sources

All accessed 2026-12-01.

## Paper

- Zhang, Weng, Chen, Hsieh, Daniel. "Efficient Neural Network Robustness Certification with General Activation Functions." NeurIPS 2018.
  - https://arxiv.org/abs/1811.00866v1, version v1.
  - PDF https://arxiv.org/pdf/1811.00866v1, sha256 7b57198bb3693c7a32c1000f2585b7772b5e76c6954614d8d3392c7a1a32ad32, 17 pages.
  - LaTeX source https://arxiv.org/e-print/1811.00866v1, sha256 63cd9b45727d677ba300bcdb8f65fa8cf84001551aeb5ca7e9ebed07fda911cf.
  - arXiv listing license: not checked.
  - Used for: method, evaluation setup, reported numbers (Tables 4, 5, 6), Figure 2, author block and affiliations.
- arXiv API record http://export.arxiv.org/api/query?id_list=1811.00866. Used for: title, author list, comment "Accepted by NIPS 2018".

## Code

- https://github.com/huanzhang12/CROWN-Robustness-Certification, commit c195bed8ce553b873cc3aedc6046238be9867c28, Apache License 2.0 (LICENSE file read). Used for: README (dependencies, model archive, usage), get_bounds_ours.py lines 117 to 175 (adaptive ReLU lower bound) and lines 598 to 624 (stepwise epsilon search).
- https://github.com/Verified-Intelligence/auto_LiRPA, BSD 3-Clause (LICENSE file read on the default branch through raw.githubusercontent.com; commit not recorded). Used for: license check only.
- https://pypi.org/pypi/auto_LiRPA/json, release 0.3 (2022-09-21), license field "BSD". Used for: dependency pins (torch >=1.8.0,<1.13.0; torchvision >=0.9,<0.14).
- https://github.com/huanzhang12/CertifiedReLURobustness, BSD 2-Clause (LICENSE file read on the default branch; commit not recorded). Used for: candidate 2 license check.

## Models and data

- http://jaina.cs.ucdavis.edu/datasets/adv/relu_verification/models_crown.tar (pretrained models named in the README). No response headers within 10 seconds on 2026-12-01; not downloaded.
- MNIST, to be fetched through torchvision in a later stage. No license file ships with it; no license statement found in this stage.

## Other

- arXiv API record http://export.arxiv.org/api/query?id_list=1804.09699 (Fast-Lin). Used for: candidate 2 author list.
- https://web.cs.ucla.edu/~chohsieh/ and https://samueli.ucla.edu/people/cho-jui-hsieh/ (official pages). Used for: current affiliation and the listed tutorial on neural network verification.
