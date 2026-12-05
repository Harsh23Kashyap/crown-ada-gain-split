# Data and licenses

## Our code and outputs

The code in src/, scripts/, tests/, validate/ and website/ was written for this study and is released under the MIT License (LICENSE). The same license covers our outputs in results/ and website/dist/, except the files derived from MNIST, which are released under CC BY-SA 3.0 (below).

## MNIST

- Used for: training the network on the MNIST training files, and certifying the 95 cohort and 20 development images from the test set.
- Source: the four standard idx files, mirror https://ossci-datasets.s3.amazonaws.com/mnist/ (the mirror torchvision lists), original page http://yann.lecun.com/exdb/mnist/. The sha256 of each file is in FEASIBILITY.md, and src/mnist.py refuses a file that differs.
- Not included: no MNIST file is in this repository.
- License: Creative Commons Attribution-Share Alike 3.0 (https://creativecommons.org/licenses/by-sa/3.0/). Yann LeCun and Corinna Cortes hold the copyright; MNIST is a derivative of the NIST datasets. Source of this statement: the Keras dataset page, https://keras.io/api/datasets/mnist/, read 2 Dec 2026 (the original page showed only an empty directory index that day).
- Derived files that are included: results/model/mnist_3x1024.npz (weights trained on the MNIST training set, 7.4 MB), and per-image records that hold MNIST test indices, labels and certified bounds (results/, website/dist/data.json). No image pixels are included. These derived files are released under CC BY-SA 3.0, with credit to Yann LeCun and Corinna Cortes.

## The paper

Zhang, Weng, Chen, Hsieh and Daniel, "Efficient Neural Network Robustness Certification with General Activation Functions", NeurIPS 2018, https://arxiv.org/abs/1811.00866v1. The PDF and LaTeX source were read from arXiv and are not redistributed here; the arXiv listing license was not checked. Table and figure numbers are cited, and no text or figure is copied.

## Pretrained models

The models named in the released code's README (http://jaina.cs.ucdavis.edu/datasets/adv/relu_verification/models_crown.tar) did not respond on 1 December 2026 and were not used.

## Code that was read

- CROWN-Robustness-Certification, https://github.com/huanzhang12/CROWN-Robustness-Certification, commit c195bed8ce553b873cc3aedc6046238be9867c28, Apache License 2.0 (LICENSE file read). Read for the adaptive ReLU lower bound, the radius search and the training recipe. Not copied and not run.
- auto_LiRPA, https://github.com/Verified-Intelligence/auto_LiRPA, BSD 3-Clause (LICENSE file read). License check only; not installed.

Python, npm and design dependencies are listed with their licenses in THIRD_PARTY_NOTICES.md.
